"""Run WDAutoJoin with ``python -m wd_autojoin``."""
import sys

from wd_autojoin.app import main as run_app
from wd_autojoin.startup import set_startup_enabled


def main(args):
    if args in (["--installer-startup="], ["--installer-startup=1"]):
        # The installer may set startup without launching the tray app.
        set_startup_enabled(args[0].endswith("=1"))
    else:
        run_app()


if __name__ == "__main__":
    main(sys.argv[1:])
