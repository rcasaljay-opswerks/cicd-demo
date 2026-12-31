# cicd-demo

A small Python web app used to demo a Jenkins CI/CD pipeline with Docker. It serves a greeting at `/` and `ok` at `/health`. A separate notifier container receives POSTed build alerts.

## Run locally

```sh
python3 app.py                         # http://127.0.0.1:8000/
python3 -m pytest -q                   # run the tests

docker build -t myapp .                # app image
docker run -d --name myapp -p 8081:8000 myapp          # http://127.0.0.1:8081/

docker build --target notif -t notif . # notifier image
docker run -d --name notif -p 8090:8080 notif          # POST JSON {"text": "..."} to port 8090
```

## Pipeline stages

1. **Test:** builds the Dockerfile's `test` stage, which runs pytest. A failing test fails the build.
2. **Build image:** builds `myapp:<build number>`.
3. **Deploy** (`main` only): checks the webhook credential, builds the notifier image if missing, creates the `cicd-lab` network, starts `notif`, saves the running image for rollback, and starts the new `myapp`.
4. **Verify** (`main` only): retries `curl` on `/health` for up to 2 minutes.
5. **Post:** on failure, rolls back to the previous image and sends a FAILED alert. On recovery, it sends a RECOVERED alert. It then removes the test image.

## Runbook

1. Build failed at **Test**: open the console log and fix the failing test. Nothing was deployed.
2. Build failed at **Verify**: the pipeline rolls back automatically. Check the log for `Rolled back to ...`.
3. Check the app: `curl -i http://127.0.0.1:8081/health` should return `200 ok`. If not, run `docker logs myapp`.
4. No alerts arriving: check the `notif-webhook` credential and run `docker logs notif`.
5. Rollback needs the old image: don't run `docker image prune` between builds.
