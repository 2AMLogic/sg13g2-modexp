# WIDTH=16 on SG13G2

Run from the repository root with Yosys (including ABC), OpenROAD, git,
GNU coreutils and Python 3.12. The recorded run used Yosys 0.67+post
(`b8e7da6f40ae8f552c116bf6c359b07c6533e159`), OpenROAD
`26Q3-1510-g6cb3f2b704`, and the IHP-Open-PDK v0.3.0 typical 1.20 V,
25 °C standard-cell library.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install 'klayout==0.30.14' \
    "$(python -c 'import json; print(json.load(open("layout/toolchain.json"))["klt_install"])')"
git clone --branch v0.3.0 --depth 1 --filter=blob:none --sparse \
    https://github.com/IHP-GmbH/IHP-Open-PDK.git ../IHP-Open-PDK
export PDK_ROOT="$(cd ../IHP-Open-PDK && pwd)"
git -C "$PDK_ROOT" sparse-checkout set \
    ihp-sg13g2/libs.ref/sg13g2_stdcell ihp-sg13g2/libs.tech/klayout
test "$(git -C "$PDK_ROOT" rev-parse HEAD)" = 5cccb161f7492697cfa52eb14dc03beb00bdca9e
./flow/run.sh
```

The runner checks the installed klt commit and subcommands against
`layout/toolchain.json` and the input RTL against its digest. It creates
`flow/build/` for one run. Move an earlier build aside before replaying.
The directory holds the requests' JSON responses, Yosys script and mapped
netlist, OpenROAD logs, routed DEF, GDS, as-built Verilog and extracted SPICE.
To repeat the evidence checks on these outputs, run `python3 flow/check.py`
with the same `PDK_ROOT`.

The bring-up assumes a **10 ns clock** on `clk` and 1 ns input and output
delays. Issue #1 owns signoff clock ratification. The requests select WIDTH 16,
a square floorplan at 40% utilization, 4 µm core margin, seed 1 and two routing
threads. Yosys maps against the typical Liberty. The checker looks up every
reported cell type in that library and links the P&R input digest to the
mapped netlist.

## Structural power delivery (T1 item 11)

Every `klt place-and-route` request here carries a `power` block. OpenROAD
can reach `route` on signals alone, and the sky130-specific `row_rail.emitted`
flag describes a routing obstruction. Verify power on this block with all three
checks below.

1. The SG13G2 PDN preset draws Metal1 followpin rails and straps on TopMetal1
   and TopMetal2 for VDD and VSS. Require `power.pdn`, `power.global_connect`
   and `power.tapless` to be true. This library integrates well ties in the
   cell layout and has no separate tap or endcap masters. Require both master
   fields to be present and null. For each supply, read its routed DEF
   `SPECIALNETS` entry and count positive-width rail and strap segments on
   each of the three layers.
2. Extract the merged GDS with the SG13G2 deck, abstracting `sg13g2_*` cells
   and using DEF net names. Compare it to the as-built Verilog netlist, which
   includes physical implementation changes such as clock buffers.
   Require both LVS `status` and `power_connectivity.status` to be `match`.
3. ERC declares VDD and VSS as supplies and follows conductors and vias from
   the row rails through both strap layers. Require one island per supply,
   coverage of the substrate-to-VSS and n-well-to-VDD ties, and zero findings.
   The spec uses the SG13G2 common native substrate assumption. With
   `--findings-only`, klt can exit 4 on clean connectivity because antenna
   ratios were ungraded. The runner checks the connectivity report itself.

The PDN preset and ERC stack and tie definitions follow the
[SG13G2 USB PHY example](https://github.com/2AMLogic/sg13g2-usb2-phy/tree/fde9dc937294fc69db3329fcb668b1c800402d4b/flow/par).
See the [recorded run](../verification/runs/2026-12-30/README.md) for the
results and routed files.
