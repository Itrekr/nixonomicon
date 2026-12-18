# v1.3.1 — public installation candidate

## Executed locally

- `python tests/test_public.py`: 4 tests passed (minimal host preflight, CLI argument validation, mode injection rejection, package and profile wiring).
- `python tests/test_v121.py`: 7 tests passed (automatic effects startup, real update activity and keyboard configuration).
- `python tests/test_v120.py`: 2 tests passed (activation wrapper including `--` and failure logging, timing).
- `python tests/test_conjuration.py`: 4 tests passed (native C++ policy harness, package wiring, keybindings, profiles).
- `python tests/check_geometry.py`: 29,241 geometry samples passed.
- `node tests/check_fuzzy.js`: passed.
- Bash syntax checks for the installer and display helper passed.
- The release retains the existing GPL v3 LICENSE verbatim; SHA-1 Git blob matches the original repository.

## v1.3.1 defaults and artwork

- `python tests/test_defaults.py`: 3 tests passed: exercise the shared lock-mode selector on a fresh profile, the explicit persistent override, invalid marker recovery, installer/module wiring, and authentication/fallback source invariants.
- The earlier public installer, startup/update, Conjuration and geometry checks were also rerun successfully (4 + 7 + 2 + 4 tests and 29,241 geometry samples), along with seven visibility tests and the fuzzy launcher check.
- The documentation GIFs are composed from the shipped eye atlases and Plymouth assets; they are illustrative artwork previews, not native session recordings.

## Not executed here

Nix and a graphical NixOS/KVM session are unavailable in the authoring environment. No claim is made that the standalone flake evaluates/builds or activates successfully, that the selected Zen revision is compatible, that both hardware modules build, or that the guest automatically resizes under a particular host viewer. The direct dependency revisions are pinned but `flake.lock` has not been generated. The installer generates it on the target. Previous Conjuration VM success is not a clean-install qualification.

Before a stable release: create a fresh minimal NixOS 26.11 VM and take a snapshot; run the installer with `--build-only`; then activate, reboot, authenticate, open Kitty and Zen, check Conjuration, resize to the real host resolution, test update activity, verify animated lock/unlock without enrollment, verify manual and idle lock paths, try the explicit fallback and test re-enrollment, and check rollback. Test the Framework profile separately on its target hardware. Do not test unsupported boot or storage changes on the daily driver.
