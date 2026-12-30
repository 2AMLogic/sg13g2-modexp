# sg13g2-modexp

An RSA modular-exponentiation core on the [IHP SG13G2](https://github.com/IHP-GmbH/IHP-Open-PDK) open PDK,
designed by AI agents driving
[klayout-tools](https://github.com/2AMLogic/klayout-tools) and the open-source
flow — cocotb + Icarus for verification, Yosys and OpenROAD for implementation.

It computes `base^exp mod m` by square-and-multiply over one shared, bit-serial modular multiplier, checked bit for bit against Python's `pow(base, exp, mod)`. It is the IHP SG13G2 port of [`sky130-modexp`](https://github.com/2AMLogic/sky130-modexp) and [`gf180-modexp`](https://github.com/2AMLogic/gf180-modexp): the verified RTL is taken at a pinned commit and synthesized, placed, and routed on SG13G2 standard cells.

## Status

```
Area (measured, post-layout): not yet measured
Design stage: spec
```

<!-- The two fields above are correct as they stand for a repo where nothing is
     built yet, so there is nothing to fill in here — only to keep current. They
     are a fixed-location summary a chip-level integrator reads without parsing
     the prose below, so the keys, their spelling, and their order do not change.

     Area (measured, post-layout): the as-built area of a DRC-clean,
     LVS-matched layout, as a number with units (e.g. 1.059 mm²), taken from
     this repo's own committed measurement. Never a target, a plan, or an
     estimate — the ratified bound is the AREA row of the target-specification
     table below. Until a layout exists, the literal "not yet measured".

     Design stage: exactly one token, from this ladder, in order —
     spec | schematic-sim | layout-DRC-LVS-clean | extracted-verified | silicon
     — describing what this repo has produced and recorded evidence for, never
     what it is aiming at. One token; not a range, not a hedge, not prose. -->

**Just opened, specification phase.** Nothing is designed yet, nothing has been
taped out, and nothing has been measured.

**What does not exist yet:** no pinned RTL import, no cocotb run record, no synthesized netlist, no SG13G2 PDN/place-and-route recipe, and no GDS.

**Not being built yet, and what it waits on:**

- **Pinned RTL reuse.** The RTL comes from [`sky130-modexp`](https://github.com/2AMLogic/sky130-modexp) by pinned commit (just as [`gf180-modexp`](https://github.com/2AMLogic/gf180-modexp) consumes it), rather than writing a second modular-exponentiation core.
- **SG13G2 power-grid and standard-cell flow.** `flow/` has no starter `request-par.json` on SG13G2 until tap/endcap cells and `Metal1`–`TopMetal2` PDN strap geometry are established from existing SG13G2 digital blocks (issue #2).
- **Multi-corner STA and post-layout signoff.** Waits for issue #1 target clock ratification and issue #2 flow bring-up.

## Built agent-native

Every specification, decision record, testbench, and line of documentation in
this repo is produced by AI agents working from a ratified spec and an
append-only evidence trail — not human-authored work that agents merely
assisted with. Verification is the product: every claim traces to a recorded
result. Where the agents hit friction with the open-source tooling — most often
[klayout-tools](https://github.com/2AMLogic/klayout-tools) — that friction gets
filed as a public issue against the tool itself, so the fix benefits everyone
using IHP SG13G2, not just this repo.

## Target specification (DRAFT — engineering to ratify, see issue #1)

| Parameter | Target | Stretch |
|---|---|---|
| Operation | `base^exp mod m`, iterative square-and-multiply over a shared bit-serial modular multiplier | — |
| Operand width (`WIDTH`) | 16-bit default implementation; 4, 6, and 8-bit configurations verified in cocotb | 32-bit or 64-bit |
| Functional correctness | Bit-exact against Python `pow(base, exp, mod)` for `base < mod` and `mod > 1` across randomized regressions and gate-level netlist | Formal equivalence (`klt equiv` / `formal-lec`) against pinned RTL |
| Interface | Identical ports, ready/valid handshake, and synchronous reset contract as pinned `sky130-modexp` RTL | — |
| Standard-cell library & supply | `sg13g2_stdcell`, 1.2 V ± 10 % (`1.08–1.32 V`), −40 °C to 125 °C | — |
| Signoff clock (`f_clk`) | OPEN. Draft target 100 MHz post-route STA across slow/typical/fast SG13G2 Liberty corners (vs 25 MHz on GF180 3.3 V) | 200 MHz |
| Physical signoff | DRC clean, gate-level LVS match including power connectivity, single connected island per supply (`klt erc`) | — |
| Core area | OPEN until first DRC-clean routed layout on `sg13g2_stdcell` is measured | — |

Issue #1 takes this target spec through review. A separate EE reviewer and a
separate market reviewer, neither the author of the PR or of the design, read
centrally pinned instructions and record their reviews against the PR's current
head. Once both keys pass the [ratification gate](.loom/docs/ratification-lane.md#the-gate),
the PR can proceed through the protected merge without prior operator sign-off.
The operator can veto the merge for 24 hours afterward. The `2am/ratification`
status was retired. The review instructions are not stored in this repo, and a
new push to the PR starts the reviews over.

## Repo layout

```
flow/          synthesis + place-and-route (Yosys, OpenROAD)
layout/        physical verification (DRC/LVS) + its tooling; artifact locations set by the adopted flow
measurements/  silicon characterization (empty until tape-out)
rtl/           Verilog sources
spec/          ratified spec + decision records
verification/  cocotb testbenches
```

## License

Apache License 2.0 — see [LICENSE](LICENSE).
