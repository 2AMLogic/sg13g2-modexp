# Functional verification

Install Icarus Verilog, GNU Make and `cocotb==2.0.1` in an active Python
environment. From the repository root, run

```sh
sha256sum --check rtl/modexp.sha256
for width in 4 6 8 16; do make -C verification WIDTH="$width" || exit 1; done
python verification/controls.py
```

Each width gets its own elaboration and results XML in `verification/sim_build/`.
The test reads the port widths, resets during a computation between clock edges,
waits for the aborted transaction to expire, and checks five directed and 40
random operations against Python's three-argument `pow`. Each start and done
pulse lasts one clock. The cycle bound allows two multiplies per exponent bit.
Set `MODEXP_SEED` to replay another random sequence. The log prints the actual width, stimulus seed and case count.

The controls alter temporary copies. One changes a single byte for the digest
check. The other two set the result to zero on completion or suppress the
completion pulse. The control runner requires the simulator to fail with the
corresponding mismatch or timeout.

## Recorded runs

Add a new dated record under `verification/` for each published result.

[2026-12-30 functional regression and powered route](runs/2026-12-30/README.md)
