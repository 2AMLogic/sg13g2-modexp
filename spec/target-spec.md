# SG13G2 modular exponentiation target specification

The requirements below apply to the SG13G2 port of `modexp`. The physical target is the default
16-bit implementation. Clock tiers are proposed until ratified. The review decision and its
sources are in [DR-0001](decision-records/DR-0001-target-spec.md).

## Operation and interface

The core computes `base_in ** exp_in % mod_in` by left-to-right square-and-multiply using one
shared bit-serial modular multiplier. All operands are unsigned `WIDTH`-bit values.
The caller supplies `0 <= base_in < mod_in`, `2 <= mod_in < 2**WIDTH` and
`0 <= exp_in < 2**WIDTH`. An exponent of zero gives one, including when the base is zero.
Behavior outside that domain is unspecified.

Adopt the ports and protocol of `rtl/modexp.v` at Sky130 commit
[`b8cd59f4d59486756598fad15394fc2dac5aedcb`](https://github.com/2AMLogic/sky130-modexp/blob/b8cd59f4d59486756598fad15394fc2dac5aedcb/rtl/modexp.v).

| Port | Direction and width | Contract |
|---|---|---|
| `clk` | input, 1 bit | Sample on the rising edge. |
| `rst_n` | input, 1 bit | Asserting low asynchronously aborts any operation, returns the core to idle and clears `done` and `result` to zero. |
| `start` | input, 1 bit | Pulse high for one cycle while idle. The core ignores a pulse while busy. |
| `base_in`, `exp_in`, `mod_in` | inputs, `WIDTH` bits each | Present all three at the rising edge that accepts `start`. The core latches them on that edge. |
| `done` | output, 1 bit | Pulses high for one cycle per completed operation. The next request can be accepted on the following rising edge. |
| `result` | output, `WIDTH` bits | Sample the residue while `done` is high. During a calculation this register holds intermediate values. |

## Functional verification

| DUT | Widths | Required check |
|---|---|---|
| Pinned RTL | 4, 6, 8, 16 | Run separate cocotb/Icarus elaborations. Check the actual port widths in each run. |
| SG13G2 mapped gate-level netlist with cell models | 16 | Replay the same directed vectors and seeded random transactions as the 16-bit RTL through the top-level ports. |

At each width, exercise zero base, zero exponent, the minimum and largest representable moduli,
and a base one below its modulus. Draw random exponents across the full width. Drive only
width-fitting operands and compare the sampled `result` with Python's `pow(base, exp, mod)`
for the exact triple accepted. Require one single-cycle `done` per uninterrupted request
within a finite cycle timeout, with zero unknown results, mismatches or unexpected completions.
Check reset assertion between clock edges during an operation and complete a fresh request after release.
Record DUT width, seed, vector count and timeout with each run under `verification/`.
Widths of 32 or 64 bits and formal equivalence of the netlist to the pinned RTL are stretch goals.

## Library and post-route timing

Use `sg13g2_stdcell` with a nominal supply of 1.20 V. Run both setup and hold STA at each
of the following [IHP Liberty views](https://github.com/IHP-GmbH/IHP-Open-PDK/tree/e73adb4045731ddec21634146d536380057f6a26/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib).

| Process | Supply | Temperature | Liberty file |
|---|---:|---:|---|
| Slow | 1.08 V | 125 °C | `sg13g2_stdcell_slow_1p08V_125C.lib` |
| Typical | 1.20 V | 25 °C | `sg13g2_stdcell_typ_1p20V_25C.lib` |
| Fast | 1.32 V | −40 °C | `sg13g2_stdcell_fast_1p32V_m40C.lib` |

| Proposed tier | Clock | Period | When to evaluate |
|---|---:|---:|---|
| Target | 100 MHz | 10 ns | First signoff objective for the routed core. |
| Fallback | 50 MHz | 20 ns | If the complete 100 MHz run misses setup, record the failing corner, path and slack. Rerun all corners at 20 ns and report closure as 50 MHz only if it passes. |
| Stretch | 200 MHz | 5 ns | After target closure, evaluate headroom using the same signoff checks. |

Use the final routed netlist, its extracted parasitics and propagated clock. Record the
SDC with clock uncertainty, min/max I/O delays and timing exceptions so each run can be
reproduced. Cover register and I/O paths and account for asynchronous reset release.
For each corner, report worst setup and hold slack in ns and the violation counts for both.
Passing a tier requires worst slack ≥ 0 and zero violations for **both** analyses at **every**
corner, with zero unintentionally unconstrained endpoints. A hold failure requires correction
and a fresh run. Keep the 100 MHz report alongside any fallback result.

## Physical signoff and core area

Use the final 16-bit layout and as-built gate-level reference from the same powered route.
Record the tool and PDK revisions and identify the input artifacts in the run evidence.

| Check | Pass condition |
|---|---|
| DRC | Run the SG13G2 rule deck on the routed GDS. Record the deck revision and a clean verdict with zero violations. |
| Gate-level LVS | Compare extracted layout with the as-built Verilog netlist using `reference.form = gate-level-verilog` and power connectivity enabled. Require `status = match` for signals and `power_connectivity.status = match` for supplies. |
| Supply ERC | On the same layout, declare VDD and VSS as supplies across every strap layer. Require one connected island for VDD, one for VSS, zero supply shorts and zero missing ties. |

Retain the P&R evidence for the actual PDN and the LVS and ERC reports described in the
[flow notes](../flow/README.md).

On the first DRC-clean, LVS-matched route, read the core rectangle from the final OpenROAD
database. Convert its width and height to µm using the database units per µm, and record
width × height as core area in µm². This measures the floorplanned core footprint including
whitespace. Commit the dimensions, area, route identifier and links to the DRC and LVS reports
together, then copy the measured value to the README status line. Use that area as the proposed
maximum for subsequent 16-bit routes. A follow-up decision record must justify any margin and
ratify the numeric upper bound before it becomes an acceptance criterion.
