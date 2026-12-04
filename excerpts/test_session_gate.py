"""Tests for session_gate.py. Written for this excerpt; the production code has none (see the README)."""
import unittest

from session_gate import session_kind


class SessionKind(unittest.TestCase):
    def test_the_desktop_app(self):
        # GUARDS: the desktop app's own sessions losing their connectors.
        self.assertEqual(session_kind({"CLAUDE_CODE_ENTRYPOINT": "claude-desktop"}, "", "??"), "desktop")
        self.assertEqual(session_kind({}, "node claude CLAUDE_CODE_ENTRYPOINT=claude-desktop", "??"), "desktop")

    def test_a_person_at_a_terminal(self):
        # GUARDS: a Terminal session I am sitting at being refused.
        self.assertEqual(session_kind({}, "zsh", "ttys004"), "terminal")

    def test_a_scheduled_job_is_refused(self):
        # GUARDS: an unattended job that reads mail from strangers being handed send-mail and CRM-write tools.
        for tty in ("??", "-", "", None):
            self.assertEqual(session_kind({}, "launchd", tty), "unattended")

    def test_a_job_can_opt_in_explicitly(self):
        # GUARDS: a job that does need a connector having no way to ask for one, in its own script.
        self.assertEqual(session_kind({"DESKTOP_CONNECTORS": "1"}, "", "??"), "opted-in")
        self.assertEqual(session_kind({}, "bash run.sh DESKTOP_CONNECTORS=1", "??"), "opted-in")
        self.assertEqual(session_kind({"DESKTOP_CONNECTORS": "yes"}, "", "??"), "unattended")


if __name__ == "__main__":
    unittest.main()
