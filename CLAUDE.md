# sg13g2-modexp — agent instructions

Open-source canary block: an RSA modular-exponentiation core on the IHP SG13G2 PDK,
designed and verified by AI agents — a **digital** block.

- **PDK**: IHP SG13G2 (open PDK).
  cocotb + Icarus for verification, Yosys for synthesis, OpenROAD for place-and-route.
  Layout, DRC, and LVS go through klayout-tools (`klt`).
- **Friction protocol (the canary's job)**: every time klayout-tools is
  awkward, missing a capability, or wrong for what you need, file an issue at
  `2AMLogic/klayout-tools` describing the tool gap generically — that tracker is
  scoped to the tool, so keep design-specific detail (spec values, this repo's
  content) out of it and describe the gap, not the design.
- **Verification is the product**: no claim without a testbench. Recorded
  results are append-only evidence; a result is not superseded by deletion, it
  is superseded by a later record that says why.
- Spec changes go through `spec/` with a decision record. Agents do not relax
  the ratified spec to make a result pass.
- **Ratification is a merged PR, and the status line merges with it.**
  Open the record's PR with `Status: proposed`. When ready, set
  `Status: RATIFIED` or mark only the ratified rows for a partial ratification.
  Push the status change in the ratifying PR before requesting any review.
  A change to a spec row or bound needs an EE review and a market review. For
  a process-only record with no such changes, the project requires EE review. If
  the classification is unclear, request both reviews. The reviewers must be
  distinct, and neither may have authored the PR or the design. They follow
  centrally pinned instructions and record their reviews against the current
  head. Keep reviewer files out of this repo.

  [Loom's ratification hold](.loom/docs/ratification-hold.md) can apply to a
  spec or decision record that declares ratification on merge, including a
  process-only record. When the hold applies, use
  `loom-daemon ratification-lane status <PR>` to confirm `GATE: PASS` at the
  current head before proceeding by the two-key path. This requires EE
  `approve` and a passing market verdict. The market reviewer can record
  `not-applicable` when the [gate permits it](.loom/docs/ratification-lane.md#a-market-not-applicable-17857).
  After a push, renew the applicable reviews and any required keys on the
  new head.

  Once the reviews and any applicable ratification gate pass, use
  `.loom/scripts/merge-pr.sh` for the protected merge with required checks
  enforced.
  The operator's 2026-12-03 ruling (`2AMLogic/loom#16708` and
  `2AMLogic/loom#16711`) removed the pre-merge sign-off requirement.
  The operator can veto the merge for 24 hours after it lands.
  Do not wait for `2am/ratification`. That status was removed on 2026-12-25
  and nothing posts it here.

- **Pin `sky130-modexp` RTL rather than Fork-and-Rewrite, and build a real PDN from day one.** Do not author a second modular multiplier: pin the upstream RTL commit and verify equivalence. In `flow/`, establish explicit `VDD`/`VSS` strap layers and tap/endcap geometry for `sg13g2_stdcell` so `klt lvs` with `power_connectivity` and `klt erc` pass without row-rail-only shortcuts.

## Harness bootstrap

Chain issue #2 to two existing siblings rather than inventing a bespoke flow:

- `2AMLogic/gf180-modexp` and `2AMLogic/sky130-modexp` for the pinned RTL manifest, cocotb randomized `pow(base, exp, mod)` testbenches, and gate-level replay harness.
- `2AMLogic/sg13g2-fpga` and `2AMLogic/sg13g2-usb2-phy` for IHP SG13G2 `sg13g2_stdcell` Liberty corners, Yosys/OpenROAD synthesis and PDN place-and-route recipes, and `klt` DRC/LVS/ERC verification.

<!-- BEGIN LOOM ORCHESTRATION -->
This repository uses [Loom](https://github.com/2AMLogic/loom) for AI-powered development orchestration — see the Loom repository for the full guide (roles, labels, worktrees, configuration). When installed, Loom also writes a locally-substituted copy of that guide to `.loom/CLAUDE.md`.

Work is coordinated through `loom:` labels on issues and pull requests, and the same roles run either under `loom-daemon` or by hand in an attended session — daemon mode is optional. Create the labels once with `.loom/scripts/sync-labels.sh` (an install ships `.github/labels.yml` but does not create the labels on the forge). A pull request ready for review carries `loom:review-requested`; Judge reviews it and applies `loom:pr` (approved) or `loom:changes-requested`; Doctor fixes a `loom:changes-requested` pull request and returns it to `loom:review-requested`. Only a `loom:pr` pull request gets merged, and always via this repo's merge script (`.loom/scripts/merge-pr.sh`) — never a raw forge merge command such as `gh pr merge`. Full state machine: `.loom/docs/label-state-machine.md`.
<!-- END LOOM ORCHESTRATION -->

<!-- BEGIN REPO-SKILLS -->
This repository has [Repo Skills](https://github.com/2AMLogic/repo) v0.31.18 installed —
general repository hygiene and environment commands invoked as `/repo:<command>`. Run
`/repo:help` for the command list, or see `.claude/skills/repo/SKILL.md` for the full
guide. Hygiene commands apply safe, reversible fixes by default and report each
change; run with `--ask` to review first, and `--prune` to allow irreversible
removals. Managed by `install.sh` — edit outside the markers only.
<!-- END REPO-SKILLS -->
