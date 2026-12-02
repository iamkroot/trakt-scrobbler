import unittest
from pathlib import Path
from unittest.mock import patch

import typer

from trakt_scrobbler.cli import start as start_mod


class TestStartCommand(unittest.TestCase):
    def test_missing_service_file_prints_autostart_hint(self):
        with patch.object(start_mod, "platform", "linux"), patch.object(
            start_mod,
            "get_autostart_serv_path",
            return_value=Path("/nonexistent/trakt-scrobbler.service"),
        ), patch.object(start_mod.sp, "check_call") as check_call, patch.object(
            start_mod.console, "print"
        ) as print_:
            with self.assertRaises(typer.Exit) as ctx:
                start_mod.start()

        self.assertEqual(ctx.exception.exit_code, 1)
        check_call.assert_not_called()
        self.assertIn("trakts autostart enable", print_.call_args.args[0])
