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

## Target specification

The [target specification](spec/target-spec.md) defines the checks for each row.
The clock tiers are proposed targets pending the reviews and ratification in
[DR-0001](spec/decision-records/DR-0001-target-spec.md).

| Parameter | Target | Stretch |
|---|---|---|
| Operation | `base^exp mod m`, iterative square-and-multiply over a shared bit-serial modular multiplier | — |
| Operand width (`WIDTH`) | Implement 16 bits by default. Verify RTL at 4, 6, 8 and 16 bits. | 32-bit or 64-bit |
| Functional correctness | Match Python `pow(base, exp, mod)` bit for bit for width-fitting inputs with `base < mod` and `mod > 1`. Use directed and randomized vectors at each RTL width and on the 16-bit gate-level netlist. | Formal equivalence (`klt equiv` / `formal-lec`) against pinned RTL |
| Interface | Pulse `start` for one cycle with valid operands while idle. Sample `result` on the one-cycle `done` pulse. Active-low asynchronous reset (`rst_n`). | — |
| Standard-cell library & supply | `sg13g2_stdcell`, 1.2 V ± 10 % (`1.08–1.32 V`), −40 °C to 125 °C | — |
| Signoff clock (`f_clk`) | 100 MHz target. Evaluate the 50 MHz fallback on a documented setup miss. Setup and hold must pass post-route at all three corners for the reported tier. | 200 MHz |
| Physical signoff | DRC clean, gate-level LVS match for signals and power, one connected island per supply and zero missing ties in ERC. | — |
| Core area | Measure the first DRC-clean, LVS-matched 16-bit routed core in µm² and use that baseline to propose an upper bound. | — |

Issue #1 takes this target spec through review. A separate EE reviewer and a
separate market reviewer, neither the author of the PR or of the design, read centrally pinned
instructions and record their reviews against the PR's current head; the
operator then ratifies, and the `2am/ratification` status turns green. The
review instructions are not stored in this repo, and a new push to the PR
starts the reviews over.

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
