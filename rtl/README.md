# Pinned RTL

Simulation and synthesis both read `rtl/modexp.v` from this checkout. The file
comes from `rtl/modexp.v` at commit
`b8cd59f4d59486756598fad15394fc2dac5aedcb` of sky130-modexp (Apache-2.0).
Compare the vendored bytes with the recorded SHA-256 from the repository root
using `sha256sum --check rtl/modexp.sha256`. [Upstream source](https://github.com/2AMLogic/sky130-modexp/blob/b8cd59f4d59486756598fad15394fc2dac5aedcb/rtl/modexp.v)

With operands valid, assert `start` for one clock. Sample `result` when
`done` pulses for one clock. Active-low `rst_n` resets the core asynchronously.
