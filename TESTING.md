# v1.3.0 — public installation candidate

## Executed locally

- `python tests/test_public.py`: 4 tests passed (minimal host preflight, CLI argument validation, mode injection rejection, package and profile wiring).
- `python tests/test_v121.py`: 7 tests passed (automatic effects startup, real update activity and keyboard configuration).
- `python tests/test_v120.py`: 2 tests passed (activation wrapper including `--` and failure logging, timing).
- `python tests/test_conjuration.py`: 4 tests passed (native C++ policy harness, package wiring, keybindings, profiles).
- `python tests/check_geometry.py`: 29,241 geometry samples passed.
- `node tests/check_fuzzy.js`: passed.
- Bash syntax checks for the installer and display helper passed.
- The release retains the existing GPL v3 LICENSE verbatim; SHA-1 Git blob matches the original repository.

## Not executed here

Nix and a graphical NixOS/KVM session are unavailable in the authoring environment. No claim is made that the standalone flake evaluates/builds or activates successfully, that the selected Zen revision is compatible, that both hardware modules build, or that the guest automatically resizes under a particular host viewer. The direct dependency revisions are pinned but `flake.lock` has not been generated. The installer generates it on the target. Previous Conjuration VM success is not a clean-install qualification.

Before a stable release: create a fresh minimal NixOS 26.11 VM and take a snapshot; run the installer with `--build-only`; then activate, reboot, authenticate, open Kitty and Zen, check Conjuration, resize to the real host resolution, test update activity, run the secure locker enrollment, and check rollback. Test the Framework profile separately on its target hardware. Do not test unsupported boot or storage changes on the daily driver.
