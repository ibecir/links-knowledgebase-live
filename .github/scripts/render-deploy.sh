#!/usr/bin/env bash
# Deploy one commit to one Render service and wait until it is live.
#   usage: render-deploy.sh <service-id> <commit-sha>
# Needs RENDER_API_KEY in the environment. Exits non-zero if the deploy fails or times out.
set -euo pipefail

service_id="${1:-}"
commit="${2:-}"
if [[ -z "$service_id" || -z "$commit" ]]; then
  echo "::error::Missing service id or commit. Set the GitHub variables RENDER_API_SERVICE_ID and RENDER_APP_SERVICE_ID (terraform output in infra/)."
  exit 1
fi
if [[ -z "${RENDER_API_KEY:-}" ]]; then
  echo "::error::RENDER_API_KEY is not set (GitHub secret)."
  exit 1
fi
api="https://api.render.com/v1/services/${service_id}/deploys"
auth=(-H "Authorization: Bearer ${RENDER_API_KEY}" -H "Accept: application/json")
timeout_seconds=1200 # 20 minutes: the free plan builds slowly
poll_seconds=15

echo "Deploying ${commit} to ${service_id}"
response=$(curl --silent --show-error --fail-with-body -X POST "${auth[@]}" \
  -H "Content-Type: application/json" \
  -d "{\"commitId\": \"${commit}\"}" \
  "$api")
deploy_id=$(jq -r '.id // empty' <<<"$response")
if [[ -z "$deploy_id" ]]; then
  echo "::error::Render did not return a deploy id: ${response}"
  exit 1
fi
echo "Deploy ${deploy_id} created"

deadline=$((SECONDS + timeout_seconds))
last=""
while ((SECONDS < deadline)); do
  status=$(curl --silent --show-error --fail-with-body "${auth[@]}" "${api}/${deploy_id}" | jq -r '.status')
  if [[ "$status" != "$last" ]]; then
    echo "  ${status}"
    last="$status"
  fi
  case "$status" in
    live)
      echo "Deploy ${deploy_id} is live"
      exit 0
      ;;
    *_failed | canceled | deactivated)
      echo "::error::Deploy ${deploy_id} of ${service_id} ended as ${status}; see its logs in the Render dashboard"
      exit 1
      ;;
  esac
  sleep "$poll_seconds"
done

echo "::error::Deploy ${deploy_id} of ${service_id} was not live after ${timeout_seconds}s (last status: ${last})"
exit 1
