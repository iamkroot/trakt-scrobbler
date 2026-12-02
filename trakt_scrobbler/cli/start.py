import shutil
import subprocess as sp
import sys
import time
from textwrap import dedent
from typing import Annotated

import typer

from . import CMD_NAME
from .autostart import get_autostart_serv_path
from .console import console
from .utils import _get_win_pid, _kill_task_win

app = typer.Typer()
platform = sys.platform


def _ensure_service_installed():
    """Exit with a hint instead of a traceback when the service isn't set up."""
    if platform in ("darwin", "linux") and not get_autostart_serv_path().exists():
        console.print(
            "The trakt-scrobbler service is not installed yet.\n"
            "Run [info]trakts autostart enable[/] to install it, then try again.",
            style="warning",
        )
        raise typer.Exit(1)


@app.command(
    help="Starts the trakt-scrobbler service. If already running, does nothing."
)
def start(
    restart: Annotated[
        bool, typer.Option("--restart", "-r", help="Restart the service.")
    ] = False,
):
    _ensure_service_installed()

    if platform == "darwin":
        if restart:
            sp.check_call(["launchctl", "stop", "com.iamkroot.trakt-scrobbler"])
        sp.check_call(["launchctl", "start", "com.iamkroot.trakt-scrobbler"])
    elif platform == "linux":
        cmd = "restart" if restart else "start"
        sp.check_call(["systemctl", "--user", cmd, "trakt-scrobbler"])
    else:
        pid = _get_win_pid()
        if pid and restart:
            _kill_task_win(pid)
            pid = None
        if not pid:
            # Create a truly detached, background process with no window.
            # Directly using 'START /B' won't work since it will be killed when
            # 'trakts start' exits.
            # As a workaround, use pythonw to first create a background process.

            script = dedent(f"""
                import subprocess as sp
                sp.Popen(
                    r'start "" /B "{shutil.which(CMD_NAME)}" run',
                    shell=True,
                )
                """)
            pythonw = sys.executable.replace("python.exe", "pythonw.exe")
            sp.Popen([pythonw, "-c", script])
    time.sleep(1)

    from trakt_scrobbler.cli.status import status

    status()
