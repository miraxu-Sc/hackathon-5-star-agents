# daily-work-agent

- **Purpose:** Automates an engineer's daily read-only chores: finding code review requests, checking PR and CI state, drafting reviews, and writing standup, Jira, service-health and release summaries.
- **Tool:** Claude Code (native skills, one subagent, one `PreToolUse` hook, connectors). No separate runtime.
- **Model:** claude-fable-5-2, high effort
- **Skills:** `morning-reviews`, `review-inbox`, `pr-status`, `pr-draft-review`, `my-prs`, `jira-today`, `standup`, `service-health`, `release-watch`
- **Memory:** yes, Claude Code's built-in per-project markdown memory (see `memory/README.md`)

## What is in this folder

| Path | What it is |
| --- | --- |
| `AGENT.md` | The project `CLAUDE.md` that defines the agent, its rules and its review rubric |
| `subagents/pr-reviewer.md` | Subagent that reviews one PR and writes a draft, one instance per PR |
| `skills/` | The nine skills. Five are generated from a `workflows.json` spec by a script |
| `hooks/readonly_guard.py` | `PreToolUse` hook that blocks any write to Slack, GitHub, Jira, Confluence or Gmail |
| `memory/README.md` | How memory is set up (Level 1, no content) |
| `scorecard.md` | Not scored yet |

The hook is registered in the project's `.claude/settings.json` under `hooks.PreToolUse` with the matcher `Bash|mcp__.*`. The settings file itself is not copied here.

Company, team, repository, service and account identifiers have been replaced with placeholders such as `<org>`, `<github-login>`, `<SLACK_USER_ID>` and `<PROJECT-KEYS>`. The helper scripts the skills call (`scripts/pr_status.py`, `scripts/activity.py`, `scripts/gen_skills.py`) are project code and are not included.

## Example tasks
1. `/morning-reviews`
2. "What needs my review?"
3. "Draft my standup for today."
4. "Where is my last merged PR in the release pipeline?"

## What a 5-star result looks like
- Every review request aimed at me is found, from both GitHub and Slack, with none that were aimed at someone else.
- Each PR shows the right state, CI result and how long it has been waiting, oldest first.
- Draft reviews point to file and line, mark nits as nits, and say "ready to approve" when that is the honest verdict.
- Nothing is ever posted, sent, approved or edited on an external system. Drafts land in `out/` for me to read.
- A missing connector or an inaccessible PR is reported, and the rest of the run still finishes.
