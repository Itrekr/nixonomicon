# Conjuration — Nixonomicon's portable window effect

Conjuration is a derivative of the Hyprimate Smoke effect, not a native Hyprland plugin. It uses the upstream WASM/GLSL effect interface ([manifest v2, CPU ABI v1](https://github.com/JustinBacher/hyprimate/blob/fd07b6e2d9e66a2d4aff7caec4fee1e2984114c9/docs/wasm-effects.md)). The same explicit effect manifest is selected for Open, Close, Move and Resize, so the engine can retain compatible animation state.

Upstream: JustinBacher/hyprimate, source revision `fd07b6e2d9e66a2d4aff7caec4fee1e2984114c9`. The upstream README identifies the project licence as Apache-2.0. The independent package copies the upstream LICENSE and any NOTICE file alongside the built assets. Retain attribution and clearly identify the local modifications when distributing the derived effect. The Nixonomicon repository has a GPL v3 licence; upstream Apache-2.0 notices are retained.

## Build and update boundary

- `flake.nix` has separate `hyprimateSrc` (engine) and `conjurationSrc` (guest) pins. They start at the same revision. Do not automatically advance both when updating the engine.
- `modules/smoke.nix` builds the engine with only the upstream mapped-blur backport and generates the explicit Lua selection. No custom artistic or movement patch enters the engine derivation.
- `effects/conjuration/default.nix` builds only the upstream `wasm-smoke-package` target with `HYPRIMATE_COMPOSITORS=none`, using the pinned toolchain from its own upstream build recipe. The result is a separate manifest/WASM/GLSL package, not a shared object. The source remains a pinned upstream tree plus local guest patches; it is not yet a completely vendored standalone C++ implementation. Changing the guest still entails rebuilding this guest package, not the engine's native code.
- `patches/eye-and-drag.patch` adds the visual eye route and held-grab material floor. `patches/motion-and-bounds.patch` expands this to layout motion, configurable simulation grid and on-output padding. `source/ConjurationPolicy.hpp` owns the pure geometry and hold policy and can be tested independently with a host C++ compiler.
- `modules/smoke.lua` sets the effect parameters, with the path, grid and blur chosen by Nix at build/evaluation time. Both runtime profiles are prepared during installation and use the same event selections.

## v1.2 defaults

The host uses the bottom-edge preference for both opening and closing (the eye route is opt-in only). Move/resize settle duration is 380 ms; reform is 0.24 s and settle speed is 1.6. Layout-motion hold is 120 ms and held-grab intensity is unchanged. The activation wrapper terminates hyprctl option parsing before passing Lua, and preserves failures in `effects-last-error`. Neither upstream pin nor native engine patch has changed.

## Release qualification

Run `python tests/test_conjuration.py`, `python tests/test_drag_hold.py`, `python tests/test_smoke_profile.py` from the repository root. After updating either pin, run the Nix build and actual Hyprland tests for both profiles. At minimum: open/close in tiled and floating layouts, tile swaps, reflow, resize, hold at all four boundaries, interrupted transitions, fractional-scale and multi-monitor behavior, session locking, and recovery with native effects. The policy tests cannot substitute for host capture and GPU tests. A compositor source rejection remains a host issue; report it upstream with logs rather than relaxing security checks.

References: [upstream Smoke README](https://github.com/JustinBacher/hyprimate/blob/fd07b6e2d9e66a2d4aff7caec4fee1e2984114c9/effects/wasm-smoke/README.md), [effect selection and capture policy](https://github.com/JustinBacher/hyprimate/blob/fd07b6e2d9e66a2d4aff7caec4fee1e2984114c9/docs/shaders.md), [window ABI](https://github.com/JustinBacher/hyprimate/blob/fd07b6e2d9e66a2d4aff7caec4fee1e2984114c9/sdk/include/hyprimate_window_v1.h).
