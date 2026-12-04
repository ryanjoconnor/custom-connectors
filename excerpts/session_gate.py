"""Who is asking for a connector: the gate in front of every Terminal start.

From google-mcp/terminal_entry.py. A Claude Code session started from Terminal gets the
same connectors as the desktop app, but a session nobody is watching (a scheduled job, a
script) gets none unless its own script opts in. The scheduled jobs on my Mac run Claude
with every permission and some of them read mail from strangers; being able to start a
connector must not hand them a way to send mail or write to the CRM.

Lifted: in production `session_kind()` reads its three inputs itself (this process's
environment, the parent session's environment from `ps eww`, and the parent's terminal
from `ps -o tty=`). Here they are passed in, so the decision can be tested; the order of
the checks and the answers are unchanged.
"""
OPT_IN = "DESKTOP_CONNECTORS"


def session_kind(environ, parent_env, tty):
    """Who is asking for the connector: 'desktop', 'terminal', 'opted-in' or 'unattended'.

    The asker is this process's parent, the Claude Code session. A session the desktop app
    started says so in its environment. A person's (or a lane lead's) Terminal session has a
    terminal attached. Anything else is a scheduled job or a script: nobody is watching it.
    """
    if (environ.get("CLAUDE_CODE_ENTRYPOINT") == "claude-desktop"
            or "CLAUDE_CODE_ENTRYPOINT=claude-desktop" in parent_env):
        return "desktop"
    if environ.get(OPT_IN) == "1" or f"{OPT_IN}=1" in parent_env:
        return "opted-in"
    tty = (tty or "").strip()
    return "terminal" if tty and tty not in ("??", "-") else "unattended"
