---
name: morning-reviews
description: Max's morning review run. Finds review requests in Slack, checks every PR and its CI, drafts reviews for the ones waiting on Max, and writes one digest. Use when Max says /morning-reviews, "check my reviews" or "what needs my review".
---

# Morning reviews

Read-only end to end. Run the three skills in order, then write the digest.

1. `review-inbox`: find review requests since `last_run`.
2. `pr-status`: check each PR.
3. `pr-draft-review`: draft reviews for `needs_you` PRs that aren't drafts.
4. Write `out/digest-YYYY-MM-DD.md`:

```
# Reviews, <weekday> <date>

## Needs you (<n>)
| PR | Asked by | Waiting | CI | Size | Draft verdict |
...
## CI failing on PRs you're asked to review (<n>)
## Already done (<n>)
## Merged or closed (<n>)
```

   - "Waiting" is the time since the ask, for example "2d 3h".
   - Link each PR, and link its draft in `out/reviews/`.
   - Sort "Needs you" by waiting time, oldest first.
5. Update `out/state.json` with `last_run` (now, ISO 8601 with local offset) and the PR URLs already seen.
6. Print the "Needs you" table and the digest path. Don't print the drafts.

## Report progress

So Max can watch the run on his page, log each stage with `python3 scripts/activity.py emit --skill morning-reviews --state running|done|failed --step <n> --of 4 --name "<step>" --run "$RUN"`. Emit `running` before each of the four steps, `done` at the end, and `failed` with `--detail` if a step can't finish. It only writes `out/activity.jsonl`.
