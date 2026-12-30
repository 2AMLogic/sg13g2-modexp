"""Check the klt installation used by flow/run.sh."""

import json
import re
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path

pin = json.loads(Path(__file__).with_name("toolchain.json").read_text())
install = f"Install with {sys.executable} -m pip install '{pin['klt_install']}'"
try:
    origin = distribution("klayout-tools").read_text("direct_url.json")
except PackageNotFoundError:
    origin = None
commit = json.loads(origin or "{}").get("vcs_info", {}).get("commit_id")
if commit != pin["klt_last_verified_commit"]:
    sys.exit(
        f"Expected klt {pin['klt_last_verified_commit']}, found {commit}. {install}"
    )

help_text = subprocess.check_output(
    [sys.executable, "-m", "klayout_tools.cli", "--help"], text=True
)
commands = set(re.findall(r"^    ([\w-]+)\s", help_text, re.MULTILINE))
missing = set(pin["klt_required_commands"]) - commands
if missing:
    sys.exit(f"Missing klt commands {sorted(missing)}. {install}")
