---
name: pr-status
description: Check the state of GitHub PRs (open, merged or closed, whether Max is asked to review, Max's latest review, CI and quality checks, size, Jira key). Use on a list of PR URLs, or as step 2 of /morning-reviews.
---

# PR status

Read-only. `scripts/pr_status.py` only makes GET requests through `gh api`.

## Steps

1. Collect the PR URLs (from `out/inbox-YYYY-MM-DD.json`, or from the user).
2. Run `python3 scripts/pr_status.py --me <github-login> URL ...`. It prints one JSON object per PR.
3. Read `bucket`:
   - `needs_you`: open, not by Max, and Max hasn't approved
   - `done`: Max already approved, or reviewed and isn't re-requested
   - `yours`: Max's own PR
   - `merged` or `closed`: nothing to do
4. Read `checks.overall` (`passing`, `failing`, `pending`, `none`) and `checks.failing`. Buildkite reports as a commit status named `buildkite/...`. Qlty, semgrep, GitGuardian, Spelling, CodeOwners and JIRA Ticket report as check runs.
5. If a PR returns `error`, say which one and why (usually no access), and carry on with the rest.
6. Save the merged result (inbox fields plus status) to `out/status-YYYY-MM-DD.json`.
