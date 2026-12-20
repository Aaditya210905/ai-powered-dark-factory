# Stage 1 - standalone shared-counter service.
# The implementation uses only the Python standard library, so there are no
# third-party dependencies to install. The image is fully self-contained and
# requires no outbound network access at run time.
FROM python:3.12-alpine

WORKDIR /app
COPY app.py ./

ENV PORT=8080
EXPOSE 8080

CMD ["python", "-u", "app.py"]
