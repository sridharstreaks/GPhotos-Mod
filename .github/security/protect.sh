#!/usr/bin/env bash
# Run locally as the repository administrator. Do not run in Actions.
set -euo pipefail
repo=sridharstreaks/GPhotos-Mod
base="repos/$repo"
[[ -z "${GITHUB_ACTIONS:-}" ]] || exit 1
[[ $(gh api "$base" --jq .permissions.admin) == true ]] || exit 1
[[ $(gh api "$base" --jq .default_branch) == main ]] || exit 1
env_url="$base/environments/apk-signing"
# Refuse to replace existing controls. A protected-branches-only environment
# or an environment with reviewers needs a separate manual review.
policy=$(gh api "$env_url" --jq '[.deployment_branch_policy, .protection_rules] | @json')
if [[ $(gh api "$base/branches/main" --jq .protected) == false ]]; then
  gh api --method POST "$base/rulesets" --input - --silent <<'JSON'
{
  "name": "Protect main and signing workflows",
  "target": "branch",
  "enforcement": "active",
  "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
  "rules": [
    {"type": "deletion"},
    {"type": "non_fast_forward"},
    {"type": "pull_request", "parameters": {
      "dismiss_stale_reviews_on_push": true, "require_code_owner_review": false,
      "require_last_push_approval": false, "required_approving_review_count": 0,
      "required_review_thread_resolution": true
    }}
  ]
}
JSON
fi
if [[ "$policy" == '[null,[]]' ]]; then
  gh api --method PUT "$env_url" --silent --input - <<'JSON'
{"deployment_branch_policy":{"protected_branches":false,"custom_branch_policies":true}}
JSON
  gh api --method POST "$env_url/deployment-branch-policies" -f name=main -f type=branch --silent
fi
[[ $(gh api "$base/branches/main" --jq .protected) == true ]]
[[ $(gh api "$env_url/deployment-branch-policies" --jq '.branch_policies | length == 1 and .[0].name == "main" and .[0].type == "branch"') == true ]] || {
  echo "Review the existing deployment restrictions manually." >&2
  exit 1
}
echo "Main protected. Only main can deploy to apk-signing."
echo "Move the existing key to the environment as described in SECURITY.md."
