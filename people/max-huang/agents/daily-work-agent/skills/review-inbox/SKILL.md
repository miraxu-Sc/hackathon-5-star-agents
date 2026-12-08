---
name: review-inbox
description: Find code review requests sent to Max since the last run, from Slack (DMs, group DMs, @mentions) and from GitHub review requests. Use when asked what reviews are waiting, or as step 1 of /morning-reviews.
---

# Review inbox

Read-only. Never reply, react or send anything in Slack.

## Steps

1. Read `out/state.json` if it exists. `last_run` is when the inbox was last scanned. With no state file, look back 7 days.
2. **GitHub first, because it is the only source that says who was actually asked.** Run
   `gh api -X GET search/issues -f q='is:pr is:open review-requested:<github-login> org:<org>' -f per_page=50`
   Every PR here is an ask for Max (`source: github`). Also keep `is:pr review-requested:<github-login> is:closed updated:>=<last_run>` only to mark earlier asks as merged or closed.
3. Search Slack with `mcp__Slack__slack_search_public_and_private`. Use `response_format: "concise"` and `limit: 20`, and page with `cursor` until results are older than `last_run`. Run these searches:
   - `keywords: ["github.com/<org>"]`, `filters: "to:<@<SLACK_USER_ID>> after:YYYY-MM-DD"` (DMs and group DMs Max is in)
   - `keywords: ["github.com/<org>", "<SLACK_USER_ID>"]`, `filters: "after:YYYY-MM-DD"` (messages that mention Max with a PR link, in channels too)
   - `keywords: ["<SLACK_USER_ID>"]`, `filters: "after:YYYY-MM-DD"`, `natural_language_query: "asking Max to review or approve a pull request"` (asks with no link; open the thread with `slack_read_thread` to find the link)

   Use the bare id `<SLACK_USER_ID>` as a keyword. The `<@<SLACK_USER_ID>>` form in `filters` matches nothing. Slack stores a mention as `<@<SLACK_USER_ID>|<display name>>` in the text, which the bare id matches. The `to:<@<SLACK_USER_ID>>` filter is the one that works for DMs.
4. **Decide who a message is asking.** Skip Max's own messages and bot messages. Keep a link as an ask for Max (`directed_at: max`) only when one of these holds:
   - it is in a 1:1 DM between Max and someone else;
   - the message mentions Max (`<@<SLACK_USER_ID>`);
   - GitHub lists Max as a requested reviewer (step 2), whatever Slack says.
   In a group DM or channel, a link with no mention of anyone is `directed_at: unclear`. A link that mentions someone else and not Max is `directed_at: other`. Keep both in the file for the record, but only `max` asks go on to pr-status and pr-draft-review. The digest lists `unclear` ones in a separate "Maybe yours" section.
5. Pull PR URLs out of each kept message. Slack wraps links as `<url|text>`, so take the url part. Drop suffixes like `/changes#top`.
6. Dedupe by PR URL, and merge a Slack ask with the GitHub request for the same PR. For each PR keep: `url`, `source` (`github`, `slack` or both), `directed_at`, `asked_by` (display name), `asked_at` (local time), `where` (DM, group DM, channel name or GitHub), `note` (the ask, under 120 characters), and the Slack permalink.
7. Write the list to `out/inbox-YYYY-MM-DD.json` and print a short table.

Slack user id for Max: `<SLACK_USER_ID>`. GitHub login: `<github-login>`.
