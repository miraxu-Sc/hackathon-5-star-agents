#!/usr/bin/env python3
"""PreToolUse hook: keep the agents read-only on Slack, GitHub, Jira and Confluence.

Reads the hook event as JSON on stdin. Exits 2 with a reason on stderr to block
a call, 0 to let it through.
"""
import json
import re
import shlex
import sys

# MCP tools that write to an external system. Connector tool names look like
# mcp__<server>__<tool>, and the server part differs between installs (for
# example mcp__Slack__..., mcp__claude_ai_Slack__...). So match on the tool
# name, the part after the last "__", and use the server part only where the
# tool name alone is ambiguous.
SLACK_WRITES = {"slack_send_message", "slack_send_message_draft", "slack_schedule_message",
                "slack_create_canvas", "slack_update_canvas", "slack_add_reaction"}
ATLASSIAN_WRITES = {"createJiraIssue", "editJiraIssue", "transitionJiraIssue", "addOrEditJiraIssueComment",
                    "createConfluenceContent", "updateConfluenceContent", "executeWrite", "executeDestructive"}
GMAIL_WRITES = {"send_message", "reply", "forward", "create_draft", "update_draft", "delete_draft",
                "trash_message", "trash_thread"}
GITHUB_VERBS = re.compile(r"(create|update|merge|add|delete|submit|push|close|edit)", re.I)


def blocked_mcp(tool):
    if not tool.startswith("mcp__"):
        return False
    parts = tool.split("__")
    server, name = "__".join(parts[1:-1]).lower(), parts[-1]
    if name in SLACK_WRITES or name in ATLASSIAN_WRITES:
        return True
    if "gmail" in server and name in GMAIL_WRITES:
        return True
    return "github" in server and bool(GITHUB_VERBS.search(name))


# gh subcommands that write.
BLOCKED_GH = {
    ("pr", "review"), ("pr", "merge"), ("pr", "comment"), ("pr", "close"), ("pr", "edit"),
    ("pr", "ready"), ("pr", "create"), ("issue", "comment"), ("issue", "create"),
    ("issue", "edit"), ("issue", "close"), ("release", "create"),
}
WRITE_METHODS = {"POST", "PATCH", "PUT", "DELETE"}
FIELD_FLAGS = {"-f", "-F", "--field", "--raw-field", "--input"}


def gh_api_writes(args):
    """True when a `gh api` call would change something.

    gh api sends POST by default as soon as a field is given, so a field
    without an explicit -X GET counts as a write.
    """
    method = None
    has_field = False
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-X", "--method") and i + 1 < len(args):
            method = args[i + 1].upper()
            i += 2
            continue
        if a.startswith("--method="):
            method = a.split("=", 1)[1].upper()
        elif a.startswith("-X") and len(a) > 2:
            method = a[2:].upper()
        elif a in FIELD_FLAGS or any(a.startswith(f + "=") for f in FIELD_FLAGS if f.startswith("--")):
            has_field = True
        i += 1
    if method:
        return method in WRITE_METHODS
    return has_field


def check_shell(command):
    # Look at each simple command in a pipeline or list.
    for part in re.split(r"&&|\|\||;|\||\n", command):
        try:
            words = shlex.split(part)
        except ValueError:
            words = part.split()
        if not words:
            continue
        # Skip leading env assignments such as GH_TOKEN=x gh ...
        while words and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[0]):
            words = words[1:]
        if not words or words[0] != "gh":
            continue
        rest = words[1:]
        if len(rest) >= 2 and (rest[0], rest[1]) in BLOCKED_GH:
            return f"`gh {rest[0]} {rest[1]}` writes to GitHub"
        if rest and rest[0] == "api" and gh_api_writes(rest[1:]):
            return "`gh api` with a write method or fields (POST by default) writes to GitHub"
    return None


def decide(event):
    tool = event.get("tool_name", "")
    tool_input = event.get("tool_input") or {}
    if blocked_mcp(tool):
        return f"{tool} writes to an external system"
    if tool == "Bash":
        return check_shell(tool_input.get("command", ""))
    return None


def main():
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    reason = decide(event)
    if reason:
        print(f"Blocked by the read-only rule in CLAUDE.md: {reason}. "
              "Write the draft to out/ instead and ask Max.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
