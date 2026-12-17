# Nixonomicon

A living, esoteric Hyprland desktop for NixOS: system-reactive wallpaper, Quickshell bezel, Zen Browser, Kitty, and Conjuration smoke effects.

**v1.3.0 publication staging.** The complete desktop source and artwork have been prepared as a separate checkout; they have not yet been imported into this repository. Do not run the installation command until the full source (including `flake.nix`, `install.sh`, `assets/`, `locker/` and `wallpaper/`) is committed. A clean NixOS installation test remains outstanding.

The intended installation target is a minimal x86_64 NixOS 26.11 installation, using the existing user and a password-protected login. The installer will retain the original machine configuration and provide opt-in Framework 13 Pro settings and a KVM guest profile. No automatic repartitioning or encryption changes.

The intended command, **after the full source import**, is:

```bash
nix --extra-experimental-features 'nix-command flakes' run --no-write-lock-file github:Itrekr/nixonomicon -- install
```

Framework: append `--framework-13-pro`. KVM: append `--vm`. For an evaluation-first test append `--build-only`.

See [KVM setup](docs/KVM.md). Demo videos and stable-release qualification will follow the clean-install test.

The existing [GPL v3 licence](LICENSE) is retained. The Conjuration effect derives from Apache-2.0-licensed [Hyprimate](https://github.com/JustinBacher/hyprimate); upstream notices will accompany the source import.
