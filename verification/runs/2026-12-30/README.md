# SG13G2 bring-up, 2026-12-30

## Functional regression

Icarus 13.0 and cocotb 2.0.1 elaborated and ran each width separately.
All 180 completed results matched Python `pow`. Each run also observed an
asynchronous reset during a computation and a one-cycle completion pulse
for every subsequent request. [Replay instructions](../../README.md)

| DUT width | Stimulus seed | Directed | Random | Result |
| ---: | ---: | ---: | ---: | --- |
| 4 | 0 | 5 | 40 | Pass |
| 6 | 0 | 5 | 40 | Pass |
| 8 | 0 | 5 | 40 | Pass |
| 16 | 0 | 5 | 40 | Pass |

The clean RTL passed SHA-256 verification. A one-byte edit failed it.
At WIDTH 4, forcing zero on completion failed the first transaction
(`pow(0, 0, 2)` expected 1, got 0). Suppressing `done` failed after 54 clocks.

## Physical implementation

Yosys 0.67+post (`b8e7da6f40ae8f552c116bf6c359b07c6533e159`) mapped
WIDTH 16 to **770 instances of 25 sg13g2_stdcell masters**, including 130
`sg13g2_dfrbpq_1` flip-flops. All masters resolved in the typical Liberty.
The full per-master census is in `synth.json` inside the archive.

| Input or tool | Recorded value |
| --- | --- |
| RTL SHA-256 | `109db84055efe603af2e71506aa7630483696d84653b1de4c0c1d05171b8ed93` |
| klt | v0.10.16, `377a371962bfb448fdf6ff67c444ed79983102dc` |
| KLayout Python package | 0.30.14 |
| OpenROAD | `26Q3-1510-g6cb3f2b704` |
| IHP-Open-PDK | v0.3.0, `5cccb161f7492697cfa52eb14dc03beb00bdca9e` |
| Implementation constraints | Typical 1.20 V, 25 °C. Clock 10 ns, input/output delay 1 ns each. Bring-up assumptions pending #1. |

OpenROAD reached `route` with 5,395 components, including 4,561 fillers.
The response reported `pdn`, `global_connect` and `tapless` true, with null
tapcell and endcap masters. The routed DEF contained these positive-width wires.

| Supply | Metal1 row rails | TopMetal1 straps | TopMetal2 straps |
| --- | ---: | ---: | ---: |
| VDD | 23 | 3 | 3 |
| VSS | 24 | 3 | 3 |

Gate-level LVS of the extracted layout against the as-built Verilog returned
`match` for signals and `power_connectivity.status = match` for the 5,395
instances. Connectivity ERC returned `clean` with one VDD island, one VSS
island and zero findings. Its coverage includes both `psub_vss` and
`nwell_vdd` missing-tie checks. The spec follows the metal and via stack up
to TopMetal2 and assumes a common native substrate.

The archive contains the five klt responses, the mapped netlist, routed
DEF/GDS/as-built Verilog and extracted SPICE. The GDS includes standard-cell
geometry from the IHP-Open-PDK (Copyright 2025 IHP PDK Authors, Apache-2.0).
[Physical run archive](physical.tar.gz)

To inspect this record in a clean checkout, set `PDK_ROOT` as in the
[flow instructions](../../../flow/README.md), then run

```sh
mkdir flow/build
tar -xzf verification/runs/2026-12-30/physical.tar.gz -C flow/build
python3 flow/check.py
```
