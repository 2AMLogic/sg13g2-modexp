"""Run the three negative controls on disposable copies of the pinned RTL."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
RTL = HERE.parent / "rtl"
verify = ["sha256sum", "-c", RTL / "modexp.sha256"]
subprocess.run(verify, cwd=RTL.parent, check=True)
source = (RTL / "modexp.v").read_bytes()
with TemporaryDirectory() as temp:
    root = Path(temp)
    (root / "rtl").mkdir()
    mutant = root / "rtl/modexp.v"
    # Change exactly one byte and exercise the same integrity check used by CI.
    mutant.write_bytes(source[:-1] + b" ")
    check = subprocess.run(verify, cwd=root, check=False)
    if check.returncode != 1:
        raise SystemExit("one-byte mutation escaped detection")

    for name, finish, expected_error in [
        ("wrong-result", b"done <= 1'b1; result <= 0;", "expected 1, got 0"),
        ("missing-done", b"done <= 1'b0;", "missing completion within 54 clocks"),
    ]:
        done_high = b"done  <= 1'b1;"
        if source.count(done_high) != 1:
            raise SystemExit("could not locate the completion assignment")
        mutant.write_bytes(source.replace(done_high, finish))
        run = subprocess.run(
            [
                "make",
                "sim",
                "WIDTH=4",
                f"VERILOG_SOURCES={mutant}",
                f"SIM_BUILD={root / name}",
            ],
            cwd=HERE,
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=60,
        )
        if run.returncode == 0 or expected_error not in run.stdout:
            raise SystemExit(f"{name} did not fail as expected\n{run.stdout}")
        print(f"{name} rejected: {expected_error}")
