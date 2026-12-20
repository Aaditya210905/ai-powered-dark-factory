import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from opencode_acp import FALLBACKS, PRIMARY, REVIEWER_PRIMARY, Relay, quota_delay, reserve


def prompt(n=1):
    return {"jsonrpc": "2.0", "id": n, "method": "session/prompt",
            "params": {"sessionId": "s", "prompt": [{"type": "text", "text": "1"}]}}


def limited(n=1):
    return {"id": n, "error": {"code": -32603, "message": 'provider.free-limit: {"retryAfterMs": 30000}'}}


def overloaded(n=1):
    return {"id": n, "error": {"code": -32603, "message": "Internal error: System is overloaded",
            "data": {"errorName": "provider.internal", "service": "session", "status": 529}}}


class TestRelay(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.state = Path(folder.name)
        self.sent, self.received = [], []
        self.app = self.instance()

    def instance(self):
        relay = Relay(self.received.append, self.sent.append, self.state)
        self.addCleanup(lambda: [relay.release(t) for t in relay.turns.values()])
        relay.current["s"] = PRIMARY
        return relay

    def select(self, model, relay=None):
        req = self.sent[-1]
        self.assertEqual(req["params"]["value"], model)
        (relay or self.app).outgoing({"id": req["id"], "result": {
            "configOptions": [{"id": "model", "currentValue": model}]}})

    def test_sequence_and_cooldown(self):
        self.app.incoming(prompt())
        for model in FALLBACKS:
            self.app.outgoing(limited())
            self.select(model)
            self.assertEqual(self.sent[-1], prompt())
        ok = {"id": 1, "result": {"stopReason": "end_turn"}}
        self.app.outgoing(ok)
        self.assertEqual(self.received, [ok])
        self.app.incoming(prompt(2))
        self.assertEqual(self.sent[-1], prompt(2))
        self.app.outgoing(limited(2))
        self.assertEqual(self.received[-1], limited(2))
        self.assertEqual(quota_delay(limited()), 30)

    def test_contention(self):
        agents = [self.app] + [self.instance() for _ in range(3)]
        for i, agent in enumerate(agents):
            agent.incoming(prompt())
            agent.outgoing(limited())
            if i < 3:
                self.select(FALLBACKS[i], agent)
        self.assertEqual(self.received, [limited()])
        agents[0].outgoing({"id": 1, "result": {"stopReason": "end_turn"}})
        agents[3].incoming(prompt(2))
        self.select(FALLBACKS[0], agents[3])

    def test_reviewer_starts_on_zen_and_shares_implementer_slots(self):
        reviewer = Relay(self.received.append, self.sent.append, self.state,
                         default_model=REVIEWER_PRIMARY)
        self.app.incoming(prompt())
        self.app.outgoing(overloaded())
        self.select(FALLBACKS[0])
        reviewer.incoming(prompt(2))
        self.select("opencode/deepseek-v4.1-flash-free", reviewer)
        reviewer.outgoing(limited(2))
        self.select(FALLBACKS[1], reviewer)
        reviewer.outgoing(overloaded(2))
        self.select(FALLBACKS[2], reviewer)
        reviewer.outgoing({"id": 2, "result": {"stopReason": "end_turn"}})
        self.assertFalse(reviewer.turns)

    def test_reviewer_uses_tokenrouter_first_if_available(self):
        reviewer = Relay(self.received.append, self.sent.append, self.state,
                         default_model=REVIEWER_PRIMARY)
        reviewer.incoming(prompt())
        self.select(REVIEWER_PRIMARY, reviewer)
        reviewer.outgoing(overloaded())
        self.select(FALLBACKS[0], reviewer)
        reviewer.outgoing({"id": 1, "result": {"stopReason": "end_turn"}})

    def test_no_duplicate_work(self):
        for event in ["tool_call", "agent_message_chunk"]:
            a = self.instance()
            a.incoming(prompt())
            a.outgoing({"method": "session/update", "params": {
                "sessionId": "s", "update": {"sessionUpdate": event}}})
            a.outgoing(limited())
            self.assertEqual(self.received[-1], limited())
            self.assertEqual(self.sent[-1], prompt())

    def test_no_auth_retry(self):
        self.app.incoming(prompt())
        denied = {"id": 1, "error": {"code": 401, "message": "invalid credentials"}}
        self.app.outgoing(denied)
        self.assertEqual(self.received, [denied])
        self.assertEqual(self.sent, [prompt()])

    def test_provider_overload_forms(self):
        for error in ({"data": {"status": 529}}, {"message": 'provider.internal: {"status":"529"}'},
                      {"message": "System is overloaded"}, {"message": "HTTP 529"},
                      {"statusCode": 529, "retryAfterMs": 60000}):
            self.assertEqual(quota_delay({"error": error}), 60, error)
        for error in ({"message": "provider.internal"}, {"message": "tool failed at line 529"},
                      {"data": {"status": 401}}, {"message": "permission denied"}):
            self.assertEqual(quota_delay({"error": error}), 0, error)
        self.assertEqual(quota_delay({"result": {"status": 529}}), 0)

    def test_529_failover_and_recovery(self):
        with patch("opencode_acp.time.monotonic", return_value=100) as clock:
            self.app.incoming(prompt())
            self.app.outgoing(overloaded())
            self.select(FALLBACKS[0])
            self.assertEqual(self.sent[-1], prompt())
            ok = {"id": 1, "result": {"stopReason": "end_turn"}}
            self.app.outgoing(ok)
            self.assertEqual(self.received, [ok])
            clock.return_value = 161
            self.app.incoming(prompt(2))
            self.select(PRIMARY)

    def test_529_skips_busy_route_and_exhausts_once(self):
        with reserve(self.state, 1):
            self.app.incoming(prompt())
            self.app.outgoing(overloaded())
            self.select(FALLBACKS[1])
            self.app.outgoing(overloaded())
            self.select(FALLBACKS[2])
            self.app.outgoing(overloaded())
            self.assertEqual(self.received, [overloaded()])
            self.assertFalse(self.app.turns)

    def test_529_after_work_only_switches_on_next_prompt(self):
        for event in ("tool_call", "tool_call_update", "agent_message_chunk", "permission"):
            with self.subTest(event=event):
                agent = self.instance()
                agent.incoming(prompt())
                method = "session/request_permission" if event == "permission" else "session/update"
                agent.outgoing({"method": method, "params": {
                    "sessionId": "s", "update": {"sessionUpdate": event}}})
                agent.outgoing(overloaded())
                self.assertEqual(self.received[-1], overloaded())
                self.assertEqual(self.sent[-1], prompt())
                agent.incoming(prompt(2))
                self.select(FALLBACKS[0], agent)
                self.assertEqual(self.sent[-1], prompt(2))
                agent.outgoing({"id": 2, "result": {"stopReason": "end_turn"}})

    def test_unroutable_backup(self):
        self.app.incoming(prompt())
        self.app.outgoing(limited())
        self.select(FALLBACKS[0])
        self.app.outgoing({"id": 1, "error": {"message": "provider.no-route"}})
        self.select(FALLBACKS[1])
        self.assertEqual(self.sent[-1], prompt())

    def test_separate_process_cannot_claim_busy_slot(self):
        def check():
            return subprocess.run(
                [sys.executable, "-B", "-c",
                 "from opencode_acp import *; lock=reserve(Path(sys.argv[1]),1); "
                 "sys.exit(33 if lock is None else 0)", str(self.state)],
                cwd=Path(__file__).parent, timeout=10).returncode
        with reserve(self.state, 1):
            self.assertEqual(check(), 33)
        self.assertEqual(check(), 0)

    def test_cancel_pending(self):
        self.app.incoming(prompt())
        self.app.outgoing(limited())
        late = self.sent[-1]["id"]
        self.app.incoming({"method": "session/cancel", "params": {"sessionId": "s"}})
        self.app.outgoing({"id": late, "result": {}})
        self.assertEqual(self.received[-1]["result"]["stopReason"], "cancelled")
        self.assertFalse(self.app.turns)
        with reserve(self.state, 1):
            self.assertIsNone(reserve(self.state, 1))

    def test_copilot_delayed_catalog(self):
        with reserve(self.state, 1), patch("opencode_acp.time.monotonic", return_value=100) as clock:
            self.app.incoming(prompt())
            self.app.outgoing(limited())
            rejected = {"code": -32602, "message": "model missing"}
            self.app.outgoing({"id": self.sent[-1]["id"], "error": rejected})
            clock.return_value = 107
            self.app.tick()
            self.select("github-copilot/auto")
            self.assertEqual(self.sent[-1], prompt())

    def test_revert_after_limit(self):
        with patch("opencode_acp.time.monotonic", return_value=100) as clock:
            self.app.incoming(prompt())
            self.app.outgoing(limited())
            self.select(FALLBACKS[0])
            self.app.outgoing({"id": 1, "result": {}})
            clock.return_value = 131
            self.app.incoming(prompt(2))
            self.select(PRIMARY)
            self.assertEqual(self.sent[-1], prompt(2))


if __name__ == "__main__":
    unittest.main()
