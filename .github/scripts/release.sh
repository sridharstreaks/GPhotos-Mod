#!/usr/bin/env bash
set -euo pipefail
# Only 404 means "new version". Authentication and service errors must stop publication.
case "$1" in
  404) echo 'publish=true' ;;
  200) echo 'publish=false' ;;
  *) echo "GitHub release lookup failed (HTTP $1)" >&2; exit 1 ;;
esac
