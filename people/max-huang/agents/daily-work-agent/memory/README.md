# Memory

- [x] **Level 1, setup only (default):** describe how the memory works. No memory content.
- [ ] **Level 2, setup plus sanitised examples:** add 2-3 example files with the real structure and made-up content.
- [ ] **Level 3, real memory:** not in this repo. It is public, so share real memory privately if you want it reviewed.

## Setup
- **Type:** Claude Code's built-in file memory, a markdown folder per project.
- **Where it lives:** `~/.claude/projects/<project-path-slug>/memory/`, outside the repository, so it is never committed.
- **Layout:** `MEMORY.md` is the index, one line per memory with a link and a short hook. Each memory is its own file holding one fact, with frontmatter: `name` (kebab-case slug), `description` (one line, used to decide relevance) and `metadata.type` (`user`, `feedback`, `project` or `reference`). Files link to each other with `[[name]]`.
- **When it is read:** `MEMORY.md` is loaded at the start of every session in that project. Individual files are read when their description looks relevant to the task.
- **When it is written:** by the agent during a session, when I correct its approach, state a standing preference, or ask it to remember something. It updates an existing file instead of adding a duplicate.
- **How facts are checked before saving:** a fact must be durable (applies to later sessions) and applicable (would change behaviour). If a memory names a file, function or flag, the agent checks it still exists before relying on it. Memories that turn out wrong are deleted.
- **Hygiene:** no scheduled routine. Pruning happens when a memory is found stale or wrong during use.
- **What is kept out:** secrets, anything a connector returned (Slack, Jira or email content), teammates' messages, records of finished work, and anything the repository already records.

Separate from memory, the skills keep run state in `out/state.json` (last run time and PRs already seen). `out/` is git-ignored.
