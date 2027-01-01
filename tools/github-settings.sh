#!/usr/bin/env bash
# Apply this repo's GitHub settings. Safe to run again. The owner runs it; CI never does.
# Needs the GitHub CLI signed in as the owner: gh auth login
set -euo pipefail
repo="${1:-Prabhakar-cg/llm-lab}"
put() { echo "- $1"; gh api --silent -X "$2" "repos/$repo$3" --input -; }

put "squash merges only, delete merged branches, no wiki or projects, only collaborators open pull requests" PATCH "" <<'J'
{"allow_squash_merge": true, "allow_merge_commit": false, "allow_rebase_merge": false,
 "squash_merge_commit_title": "PR_TITLE", "squash_merge_commit_message": "PR_BODY",
 "delete_branch_on_merge": true, "allow_update_branch": true, "has_wiki": false, "has_projects": false,
 "pull_request_creation_policy": "collaborators_only",
 "security_and_analysis": {"secret_scanning": {"status": "enabled"},
                           "secret_scanning_push_protection": {"status": "enabled"}}}
J

put "Actions: only GitHub's own, pinned to a commit" PUT /actions/permissions <<'J'
{"enabled": true, "allowed_actions": "selected", "sha_pinning_required": true}
J
put "Actions: no others allowed" PUT /actions/permissions/selected-actions <<'J'
{"github_owned_allowed": true, "verified_allowed": false, "patterns_allowed": []}
J
put "Actions: read-only token that can't approve pull requests" PUT /actions/permissions/workflow <<'J'
{"default_workflow_permissions": "read", "can_approve_pull_request_reviews": false}
J
put "Actions: outsiders' runs wait for approval" PUT /actions/permissions/fork-pr-contributor-approval <<'J'
{"approval_policy": "all_external_contributors"}
J

if ! gh api --silent "repos/$repo/pages" 2>/dev/null; then
  put "Pages: on" POST /pages <<<'{"build_type": "workflow"}'
fi
put "Pages: published by the docs workflow, on its own address" PUT /pages <<'J'
{"build_type": "workflow", "cname": "handbook.oceans3.dev"}
J

put "private vulnerability reports" PUT /private-vulnerability-reporting </dev/null
put "Dependabot alerts" PUT /vulnerability-alerts </dev/null
put "Dependabot security fixes" PUT /automated-security-fixes </dev/null

id=$(gh api "repos/$repo/rulesets" --jq '.[] | select(.name == "main") | .id')
if [ -n "$id" ]; then method=PUT path="/rulesets/$id"; else method=POST path=/rulesets; fi
# 0 approvals, because an owner can't approve their own pull request. 15368 is GitHub Actions.
put "main: pull request and green checks needed; no force push or deletion, for the owner too" "$method" "$path" <<'J'
{"name": "main", "target": "branch", "enforcement": "active", "bypass_actors": [],
 "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
 "rules": [
   {"type": "deletion"},
   {"type": "non_fast_forward"},
   {"type": "required_linear_history"},
   {"type": "pull_request", "parameters": {
     "required_approving_review_count": 0, "dismiss_stale_reviews_on_push": true,
     "require_code_owner_review": false, "require_last_push_approval": false,
     "required_review_thread_resolution": true, "allowed_merge_methods": ["squash"]}},
   {"type": "required_status_checks", "parameters": {
     "strict_required_status_checks_policy": false,
     "required_status_checks": [{"context": "checks", "integration_id": 15368}]}}]}
J

put "CodeQL code scanning" PATCH /code-scanning/default-setup <<'J'
{"state": "configured", "query_suite": "default"}
J
echo "Done."
