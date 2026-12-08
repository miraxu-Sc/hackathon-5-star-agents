# Max's work agents

Claude Code setup that automates Max's daily engineering work. Everything here is Claude Code native: skills, a subagent, a hook, connectors and this file. There is no separate runtime.

## Who this is for

Max, a software engineer on a backend analytics team. See `web/profile.json` for the full profile, systems and toolchain, and `docs/` for the maps behind it.

## Rules

- **Read-only on external systems.** Never send Slack messages, post or approve GitHub reviews, comment on PRs or issues, or create or edit Jira and Confluence content from these skills. The `PreToolUse` hook in `.claude/settings.json` blocks those calls. Writes come in a later version and each one needs Max's yes.
- Run output goes in `out/` (git-ignored). It holds teammates' messages, so never commit it.
- Use `gh` for GitHub. Use the Slack, Atlassian and Glean connectors for the rest.
- Times are <local timezone>.

## Skills

| Skill | What it does |
| --- | --- |
| `/morning-reviews` | Runs the whole review flow and writes `out/digest-YYYY-MM-DD.md` |
| `review-inbox` | Finds code review requests in Slack since the last run |
| `pr-status` | Gets each PR's state, review status and CI through `scripts/pr_status.py` |
| `pr-draft-review` | Writes draft reviews with the `pr-reviewer` subagent, one per PR |
| `my-prs`, `jira-today`, `standup`, `service-health`, `release-watch` | Generated from `workflows.json`. Never edit them by hand |

`workflows.json` is the source of truth for Max's workflows: steps, tools, and which toolchain area each covers. `python3 scripts/gen_skills.py` writes the skills, and the web page draws the same data as flows.

## Review rubric

Draft reviews check, in order: correctness and edge cases, tests (unit and `-tags integration`), the repo's own `CLAUDE.md`, the team's microservice standards (a numbered list kept in a team doc), then readability. Point to file and line. Mark nits as nits.

## Development

- `python3 -m unittest discover -s tests` runs the tests.
- `python3 scripts/gen_skills.py` regenerates the skills from `workflows.json` (`--check` fails if they are stale).
- `python3 scripts/serve.py` runs the web app on http://127.0.0.1:8765 (tabs: Profile, Toolchain, Skills, Activity).
- `python3 scripts/build_web.py` builds `web/dist/index.html` with the profile data inlined.
