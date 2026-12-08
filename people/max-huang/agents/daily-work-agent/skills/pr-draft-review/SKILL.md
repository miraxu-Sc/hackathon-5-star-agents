---
name: pr-draft-review
description: Write a draft code review for open PRs waiting on Max, using the pr-reviewer subagent, one per PR in parallel. Drafts go to out/reviews/ and are never posted. Use when asked to review a PR, or as step 3 of /morning-reviews.
---

# Draft review

Read-only. Nothing is posted to GitHub. Max reads the draft and decides.

## Steps

1. Take the PRs with `bucket: needs_you` and `draft: false` from `out/status-YYYY-MM-DD.json`, or the PR the user named.
2. For each PR, start the `pr-reviewer` subagent with: the PR URL, the asker and their Slack note, the check summary, and the Jira key. Start them together so they run in parallel. At most 5 at a time.
3. Each subagent writes `out/reviews/<repo>-<number>.md` and returns a one-line verdict: `ready to approve`, `small changes`, `needs discussion` or `blocked by CI`.
4. Collect the verdicts for the digest.
