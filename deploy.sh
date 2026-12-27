#!/usr/bin/env bash
# Build the image in Cloud Build and deploy it to Cloud Run (project hivaladvisors-com).
# Settings and secrets come from the local .env file (git-ignored, never baked
# into the image) and are passed to Cloud Run as environment variables.
set -euo pipefail
cd "$(dirname "$0")"

[ -f .env ] || { echo "Missing .env: copy .env.example to .env and fill it in." >&2; exit 1; }

export CLOUDSDK_ACTIVE_CONFIG_NAME=hivaladvisors
IMAGE=us-central1-docker.pkg.dev/hivaladvisors-com/cloud-run-source-deploy/hivaladvisors:$(date +%Y%m%d-%H%M%S)

# Convert .env into a Cloud Run env-vars file (values JSON-quoted, so any character is safe).
ENV_FILE=$(mktemp)
trap 'rm -f "$ENV_FILE"' EXIT
python3 - "$ENV_FILE" <<'PY'
import json, sys
out = []
for line in open(".env"):
    line = line.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    key, value = line.split("=", 1)
    value = value.strip().strip('"').strip("'")
    if value:
        out.append(f"{key.strip()}: {json.dumps(value)}")
open(sys.argv[1], "w").write("\n".join(out) + "\n")
for required in ("SECRET_KEY", "DATABASE_URL"):
    if not any(l.startswith(required + ":") for l in out):
        sys.exit(f"{required} is missing from .env")
PY

gcloud builds submit --project hivaladvisors-com --region us-central1 --tag "$IMAGE" .
gcloud run deploy hivaladvisors --project hivaladvisors-com --region us-central1 --image "$IMAGE" \
  --env-vars-file "$ENV_FILE"
