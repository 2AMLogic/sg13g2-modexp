# DR-0001 — SG13G2 operating point and area baseline

Status: proposed. This record and the [target specification](../target-spec.md) are ratified on
merge after the reviews and operator sign-off below.

## Decisions

- **Reuse the interface.** The SG13G2 port will consume the same RTL that defines the upstream
  transaction. A caller pulses `start` while idle, samples `result` on `done` and can abort by
  asserting `rst_n` low between clock edges. Keeping those semantics lets the two ports share
  stimulus and expected results. [Pinned Sky130 RTL](https://github.com/2AMLogic/sky130-modexp/blob/b8cd59f4d59486756598fad15394fc2dac5aedcb/rtl/modexp.v)
- **Target 100 MHz, fall back to 50 MHz, stretch to 200 MHz.** Keep the SG13G2 draft's 10 ns
  objective for the first route. Doubling the period to 20 ns gives bring-up a specific target
  if extracted setup misses at 10 ns. Halving it to 5 ns tests headroom after closure.
  The GF180 port proposed 25 MHz at nominal 3.3 V. A different library, supply and routed
  interconnect require an independent timing measurement here. [SG13G2 draft](https://github.com/2AMLogic/sg13g2-modexp/blob/296a37772540e1e912a0bbc444ba0d91918354d1/README.md#L55-L73) · [GF180 target specification](https://github.com/2AMLogic/gf180-modexp/blob/590eeb2facd5e28e80f9e5bf486acb2e34d7f3c9/spec/target-spec.md)
- **Check all three 1.20 V family views.** Slow at low supply and high temperature exercises
  long delays, and fast at high supply and low temperature exercises short delays. Typical
  anchors the nominal operating point. Clock and data delays both vary, so each view must
  pass both setup and hold. [Pinned IHP standard-cell libraries](https://github.com/IHP-GmbH/IHP-Open-PDK/tree/e73adb4045731ddec21634146d536380057f6a26/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib)
- **Defer the numeric area bound.** The GF180 port reports 74,680.7 µm² post-layout. SG13G2
  cell dimensions, row utilization and power routing determine this port's footprint. The first
  DRC-clean, LVS-matched SG13G2 core supplies the baseline for a separately ratified bound.
  [GF180 measured area](https://github.com/2AMLogic/gf180-modexp/blob/590eeb2facd5e28e80f9e5bf486acb2e34d7f3c9/README.md#L18) · [SG13G2 power checks](../../flow/README.md)

## Ratification

Two distinct reviewers, neither an author of the PR nor of the design, record the EE and
market reviews under the centrally pinned instructions. Each review names the current PR
head SHA. The operator ratifies that same head and `2am/ratification` must succeed on it
before merge. A new push requires fresh reviews and operator ratification on the new head.
