"""Band ACP launcher for OpenCode. One child per launcher, no credential handling."""
import json
import os
from pathlib import Path
import queue
import re
import subprocess
import sys
import threading
import time
import uuid

PRIMARY = "nebius/deepseek-ai/DeepSeek-V4.1-Flash-1017-fast"
REVIEWER_PRIMARY = "opencode/deepseek-v4.1-flash-free"
FALLBACKS = (
    "tokenrouter/deepseek/deepseek-v4.1-flash-1214-free",
    "github-copilot/auto",
    "openrouter/nvidia/nemotron-3.5-lightning:free",
)
STATE = Path(__file__).resolve().parents[1] / "checks" / "fallback-slots"


def reserve(directory, index):
    """OS lock released automatically if a launcher exits or crashes."""
    directory.mkdir(parents=True, exist_ok=True)
    handle = (directory / f"slot-{index}.lock").open("a+b")
    try:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        handle.close()
        return None
    return handle


def quota_delay(reply):
    """Recognize provider throttling and overload in ACP errors, including wrapped JSON."""
    error = reply.get("error")
    if not error:
        return 0
    msg = json.dumps(error).lower()
    # OpenCode may return the HTTP status in data or serialize it in the message.
    # An arbitrary number in a tool error or a generic provider.internal is not enough.
    overloaded = re.search(
        r'\b(?:status(?:_?code)?|code)\\?"?\s*:\s*\\?"?529\b|'
        r'\bhttp(?:/\d+(?:\.\d+)?)?\s+529\b|\bsystem is overloaded\b', msg)
    limited = re.search(r'\b429\b|rate[ _-]?limit|provider\.free-limit|free usage limit|'
                        r'quota.{0,25}(exceeded|exhausted|reached)|insufficient.quota|'
                        r'out of credits|too many requests', msg)
    if not (overloaded or limited):
        return 0
    delay = re.search(r'retryafterms\\?"?\s*:\s*(\d+)', msg)
    return max(1, int(delay[1]) / 1000) if delay else 60


class Relay:
    def __init__(self, client, child, state=STATE, default_model=PRIMARY):
        self.client, self.child, self.state = client, child, state
        self.default_model = default_model
        self.primary = {}
        self.current = {}
        self.turns = {}
        self.switches = {}
        self.settings = {}
        self.cooldown = {}
        self.prefix = "route-" + uuid.uuid4().hex

    def release(self, turn):
        if turn.get("lock") is not None:
            turn.pop("lock").close()

    def finish(self, turn, reply):
        self.release(turn)
        self.turns.pop(turn["request"]["id"], None)
        self.client(reply)

    def advance(self, turn):
        self.release(turn)
        sid = turn["sid"]
        routes = (self.primary.get(sid, self.default_model), *FALLBACKS)
        while turn["index"] + 1 < len(routes):
            turn["index"] += 1
            index = turn["index"]
            model = routes[index]
            if self.cooldown.get(model, 0) > time.monotonic():
                continue
            if index:
                lock = reserve(self.state, index)
                if lock is None:
                    continue
                turn["lock"] = lock
            turn["model"] = model
            if self.current.get(sid) == model:
                self.child(turn["request"])
            else:
                self.select(turn)
            return
        self.finish(turn, turn.get("failure") or {
            "jsonrpc": "2.0", "id": turn["request"]["id"],
            "error": {"code": -32000, "message": "All fallback routes busy, limited or unavailable."}})

    def select(self, turn):
        key = self.prefix + uuid.uuid4().hex
        self.switches[key] = turn
        turn["deadline"] = time.monotonic() + 15
        self.child({"jsonrpc": "2.0", "id": key, "method": "session/set_config_option",
                    "params": {"sessionId": turn["sid"], "configId": "model", "value": turn["model"]}})

    def tick(self):
        now = time.monotonic()
        for key, turn in list(self.switches.items()):
            if now >= turn["deadline"]:
                self.switches.pop(key)
                self.current.pop(turn["sid"], None)
                self.finish(turn, {"jsonrpc": "2.0", "id": turn["request"]["id"],
                                   "error": {"code": -32000, "message": "OpenCode model switch timed out."}})
        for turn in list(self.turns.values()):
            if turn.get("retry_at", float("inf")) <= now:
                turn.pop("retry_at")
                self.select(turn)

    def incoming(self, obj):
        method, params = obj.get("method"), obj.get("params") or {}
        sid = params.get("sessionId")
        if method == "session/prompt" and sid and "id" in obj:
            turn = {"request": obj, "sid": sid, "index": -1, "started": False}
            self.turns[obj["id"]] = turn
            self.advance(turn)
        else:
            if method in ("session/set_config_option", "session/set_model") and sid:
                if params.get("configId") == "model" or method == "session/set_model":
                    self.settings[obj["id"]] = (sid, params.get("value") or params.get("modelId"))
            if method == "session/cancel":
                for turn in list(self.turns.values()):
                    if turn["sid"] == sid:
                        turn["started"] = True
                        pending = [k for k, t in self.switches.items() if t is turn]
                        if pending or "retry_at" in turn:
                            for key in pending:
                                self.switches.pop(key)
                            self.current.pop(sid, None)
                            self.finish(turn, {"jsonrpc": "2.0", "id": turn["request"]["id"],
                                               "result": {"stopReason": "cancelled"}})
            self.child(obj)

    def outgoing(self, obj):
        params = obj.get("params") or {}
        if "method" in obj:
            sid = params.get("sessionId")
            update = params.get("update") or {}
            if (obj["method"] == "session/request_permission" or
                    update.get("sessionUpdate") in ("tool_call", "tool_call_update", "agent_message_chunk")):
                for turn in self.turns.values():
                    if turn["sid"] == sid:
                        turn["started"] = True
            self.client(obj)
            return
        key = obj.get("id")
        result = obj.get("result") or {}
        if isinstance(key, str) and key.startswith(self.prefix):
            turn = self.switches.pop(key, None)
            if not turn:
                return
            options = result.get("configOptions", []) if isinstance(result, dict) else []
            selected = next((v.get("currentValue") for v in options if v.get("id") == "model"), None)
            if not obj.get("error") and selected == turn["model"]:
                self.current[turn["sid"]] = selected
                self.child(turn["request"])
            elif (turn["model"] == "github-copilot/auto" and not turn.get("waited")
                  and (obj.get("error") or {}).get("code") == -32602):
                # Copilot advertises individual models before its account catalog loads.
                turn["waited"] = True
                turn["retry_at"] = time.monotonic() + 6
            elif not turn["index"]:
                self.finish(turn, {"jsonrpc": "2.0", "id": turn["request"]["id"],
                                   "error": {"code": -32000, "message": "Primary model unavailable."}})
            else:
                self.advance(turn)
            return
        if key in self.settings:
            sid, value = self.settings.pop(key)
            if not obj.get("error") and value:
                self.primary[sid] = self.current[sid] = value
        if key in self.turns:
            turn = self.turns[key]
            delay = quota_delay(obj)
            if delay:
                self.cooldown[turn["model"]] = time.monotonic() + delay
            # An advertised backup can still lack an active provider route.
            missing = turn["index"] > 0 and "provider.no-route" in str(obj.get("error", ""))
            if (delay or missing) and not turn["started"]:
                turn["failure"] = obj
                self.advance(turn)
            else:
                self.finish(turn, obj)
            return
        self.client(obj)


def send(stream, message):
    stream.write((json.dumps(message, ensure_ascii=False) + "\n").encode("utf-8"))
    stream.flush()


def main():
    exe = Path(os.environ["APPDATA"]) / "npm/node_modules/@opencode/cli/bin/opencode.exe"
    proc = subprocess.Popen([str(exe), "acp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    # Band may send the first prompt before an explicit model selection.
    default = REVIEWER_PRIMARY if "reviewer" in sys.argv[1:] else PRIMARY
    relay = Relay(lambda msg: send(sys.stdout.buffer, msg), lambda msg: send(proc.stdin, msg),
                  default_model=default)
    events = queue.Queue()

    def read(stream, handler):
        try:
            for line in stream:
                events.put((handler, json.loads(line)))
        finally:
            events.put((None, None))

    for stream, handler in [(sys.stdin.buffer, relay.incoming), (proc.stdout, relay.outgoing)]:
        threading.Thread(target=read, args=(stream, handler), daemon=True).start()
    try:
        while True:
            try:
                handler, obj = events.get(timeout=0.25)
                if handler is None:
                    break
                handler(obj)
            except queue.Empty:
                pass
            relay.tick()
    finally:
        for turn in relay.turns.values():
            relay.release(turn)
        proc.stdin.close()
        try:
            proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            proc.terminate()


if __name__ == "__main__":
    main()
