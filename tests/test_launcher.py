"""Exercise the two local launch groups without binding ports or starting processes."""

import errno
from html import escape
from importlib.metadata import distribution
import unittest
from unittest.mock import Mock, patch

import start_lessons as guide


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.socket = self.enterContext(patch.object(guide.socket, "socket"))
        self.probe = self.socket.return_value.__enter__.return_value
        self.http = self.enterContext(patch.object(guide, "HTTPConnection"))
        self.spawn = self.enterContext(patch.object(guide.subprocess, "Popen"))
        self.sleep = self.enterContext(patch.object(guide.time, "sleep", side_effect=KeyboardInterrupt))
        self.output = self.enterContext(patch("builtins.print"))
        self.notebook = guide.ROOT / "notebooks" / "01_one_qubit.py"

    def test_occupied_last_port_aborts_whole_group(self):
        self.probe.bind.side_effect = [None] * 11 + [OSError(errno.EADDRINUSE, "In use")]
        with self.assertRaisesRegex(SystemExit, "2728 is already in use"):
            guide.main([])
        self.spawn.assert_not_called()
        self.http.assert_not_called()

    def test_listen_failure_is_not_an_invitation_to_reuse(self):
        self.probe.listen.side_effect = PermissionError(errno.EACCES, "Access denied")
        with self.assertRaisesRegex(SystemExit, "Cannot listen on 127.0.0.1:2729"):
            guide.main(["--investigations"])
        self.spawn.assert_not_called()
        self.http.assert_not_called()

    def test_pinned_marimo_filename_markup(self):
        template = distribution("marimo").locate_file("marimo/_static/index.html").read_text()
        response = self.http.return_value.getresponse.return_value
        response.status = 200
        for name in (self.notebook.name, str(self.notebook.relative_to(guide.ROOT)), str(self.notebook)):
            response.read.return_value = template.replace("{{ filename }}", escape(name)).encode()
            self.assertTrue(guide.is_serving(self.notebook, 2718))
        wrong = guide.ROOT.parent / "another checkout" / self.notebook.name
        response.read.return_value = template.replace("{{ filename }}", escape(str(wrong))).encode()
        with self.assertRaisesRegex(SystemExit, "Unexpected page"):
            guide.is_serving(self.notebook, 2718)

    def test_wait_for_server_and_close_connection(self):
        self.http.return_value.request.side_effect = ConnectionRefusedError
        self.assertFalse(guide.is_serving(self.notebook, 2718))
        self.http.return_value.close.assert_called_once()

    def test_exit_during_startup_stops_only_live_children(self):
        children = [Mock() for _ in range(5)]
        for child in children:
            child.poll.return_value = None
        children[0].poll.return_value = 1
        self.spawn.side_effect = children
        with self.assertRaisesRegex(SystemExit, "Could not start lab_01_pairs.py"):
            guide.main(["--investigations"])
        self.http.assert_not_called()
        children[0].terminate.assert_not_called()
        for child in children[1:]:
            child.terminate.assert_called_once()
        for child in children:
            child.wait.assert_called_once()

    def test_both_groups_keep_their_navigation_ports(self):
        for args, group, first, count in (([], "lessons", 2717, 12),
                                         (["--investigations"], "investigations", 2729, 5)):
            with self.subTest(group=group), patch.object(guide, "is_serving", return_value=True):
                self.spawn.reset_mock()
                self.spawn.return_value.poll.return_value = None
                guide.main(args)
                commands = [call.args[0] for call in self.spawn.call_args_list]
                self.assertEqual([int(cmd[-1]) for cmd in commands], list(range(first, first + count)))
                self.assertTrue(all(cmd[-4:-1] == ["--host", "127.0.0.1", "--port"] for cmd in commands))
                self.output.assert_any_call(
                    f"All {count} {group} are open. Start at http://127.0.0.1:{first}/", flush=True
                )
                self.assertEqual(self.spawn.return_value.terminate.call_count, count)
