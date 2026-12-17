# Nixonomicon

A living, esoteric Hyprland desktop for NixOS. The wallpaper reflects machine activity rather than merely decorating the screen. An animated eye, tides, storm, lunar and seasonal symbols, storage marks, notification pulses and update runes form the interface. An integrated Quickshell bezel contains the launcher and session controls. Zen Browser and Kitty are the default browser and terminal. Conjuration gives windows a flowing smoke form while opening, closing and moving.

**v1.3.0 public installation candidate.** The previous desktop was tested in a NixOS development VM; the standalone clean-install path and Framework hardware profile still need native qualification. Demo videos will be added after this testing.

## Install

Start with a working minimal **x86_64 NixOS 26.11** installation (ordinary `/etc/nixos/configuration.nix` and `hardware-configuration.nix`), network connectivity, sufficient free disk space and a normal user with sudo access. Do not run this as root, on another Linux distribution, or on a machine that already has a managed desktop/flake configuration. Use a disposable VM for the first test. The installer does not repartition, alter encryption or change your account password.

Review [`install.sh`](install.sh), [`flake.nix`](flake.nix) and the [module](default.nix), then run as the existing desktop user:

```bash
nix --extra-experimental-features 'nix-command flakes' run --no-write-lock-file github:Itrekr/nixonomicon -- install
```

Reboot after successful activation and log in using your normal username and password. Greetd starts Hyprland; no autologin is configured by default. The installer uses your existing account rather than creating a separate `nixonomicon` test account. Home Manager backs up conflicting files with the `.nixonomicon-backup` suffix; pre-existing backups or incompatible configurations may stop activation and require review.

Optional installation profiles and arguments:

```bash
# Framework 13 Pro, Intel Core Ultra Series 3 (physical laptop only)
nix --extra-experimental-features 'nix-command flakes' run --no-write-lock-file github:Itrekr/nixonomicon -- install --framework-13-pro
# KVM (auto-detected; explicit option for a guest)
nix --extra-experimental-features 'nix-command flakes' run --no-write-lock-file github:Itrekr/nixonomicon -- install --vm
# Build first without activating
nix --extra-experimental-features 'nix-command flakes' run --no-write-lock-file github:Itrekr/nixonomicon -- install --build-only
```

`--resolution WIDTHxHEIGHT[@HZ]` pins a VM display mode; use a mode advertised by the guest. `--no-smoke` omits the experimental Hyprimate plugin, `--tty` omits greetd and `--boot-theme` enables the optional Plymouth theme only on a host with an existing systemd initrd. The Framework and VM profiles are mutually exclusive. See [`docs/KVM.md`](docs/KVM.md).

The installer checks for a standard minimal configuration and rejects common nonstandard imports, existing desktop/login configurations and credential-bearing settings. This is a conservative preflight, not a full Nix parser or secret scanner. If your configuration is not standard, import `nixonomicon.nixosModules.default` into your own flake instead, set `nixonomicon.enable = true;` and `nixonomicon.user = "your-existing-user";`, and review `loginManager` and hardware options. The module includes Home Manager; resolve any existing duplicate/conflicting declarations manually. Keep private config out of the public checkout.

## Encrypted boot experience

For a fresh NixOS installation with passphrase-protected LUKS root and a systemd initrd, select both optional boot features:

```bash
nix --extra-experimental-features 'nix-command flakes' run --no-write-lock-file github:Itrekr/nixonomicon -- install --boot-theme --autologin
```

Append `--vm --resolution 1920x1200@60` for the KVM test, or `--framework-13-pro` for the supported physical laptop. The optional theme uses Plymouth in the existing systemd initrd; it does not change LUKS keys or disk layout. `--autologin` uses greetd's initial session once per service start; logout goes to the normal password greeter. The installer checks that the running root has a crypt device in its block ancestry; the module also requires configured initrd LUKS devices. Neither test establishes that unlock actually requires a human-entered passphrase. Do not opt in if you use unattended disk unlocking or if other people can access the running machine. Retain the normal account password for sudo and locking.

Follow the [encrypted boot test guide](docs/ENCRYPTED-BOOT.md). These options have not yet been qualified together in a fresh VM.

## Configuration and updates

The managed source and copied machine configuration live in `/etc/nixonomicon` (root-owned); your original `/etc/nixos` files remain untouched. Edit `/etc/nixonomicon/local/configuration.nix` for machine settings and `/etc/nixonomicon/local/host.nix` for Nixonomicon settings. Do not publish `local/` or copy it to GitHub. Host-specific configuration is evaluated into the Nix store as with normal flake installations; never put secrets there.

```bash
nix-switch
# Equivalent:
sudo nixos-rebuild switch --flake path:/etc/nixonomicon#desktop --no-write-lock-file
```

Nixonomicon displays update activity during real rebuilds and supported Nix operations. Direct input URLs are immutable Git revisions. The installer generates a local lock file; future dependency upgrades require deliberately updating those revisions and qualifying the new combination. `nix flake update` alone will not move a commit-pinned input. The public checkout does not contain a generated lock yet.

If `--build-only` succeeds, activate the staged installation using `sudo env NIX_CONFIG='experimental-features = nix-command flakes' nixos-rebuild switch --flake path:/etc/nixonomicon#desktop --no-write-lock-file`. For recovery, choose a previous NixOS generation at boot or run `sudo nixos-rebuild switch --rollback`. Inspect a failed staged candidate before removing or replacing it; the installer refuses to overwrite an existing `/etc/nixonomicon`.

## Keyboard

| Shortcut | Action |
| --- | --- |
| Super+Return / Super+B | Kitty / Zen |
| Super+D / Super+Shift+D | Launcher / session menu |
| Super+E | File manager |
| Super+H/J/K/L | Focus |
| Super+Shift+H/J/K/L | Move window |
| Super+Alt+H/J/K/L | Swap tiles |
| Super+1–9, 0, -, = | Workspaces 1–12 |
| Super+V / Super+F / Super+Q | Float / fullscreen / close |
| Super+Ctrl+L | Lock |
| Caps Lock | Escape |

## Hardware and rendering

- Framework 13 Pro Intel profile: upstream NixOS hardware module, 2880×1920 at 60 Hz with 1.5× scaling for `eDP-1`, wallpaper cap 60 FPS on battery and mains (visibility throttling still applies), power-profiles-daemon, thermald, fwupd, UPower, Bluetooth, zram, Intel media acceleration and diagnostics. Initialises the balanced power profile once, then respects later manual choices. Brightness remains under manual control. Adjust the panel rule if your output or panel differs.
- KVM profile: SPICE and QEMU guest services, a scale-1 preferred display mode, 60 FPS cap and automatic lightweight Conjuration profile. Host CPU/RAM/GPU allocation is configured in virt-manager, not inside NixOS.
- The desktop defaults to standard Hyprland animations if Conjuration cannot be activated. `nixonomicon-effects status`, `diagnose`, `on`, `off`, `profile auto|compat|full` control the renderer. Explicit `off` persists; fresh graphical sessions automatically attempt activation otherwise. Conjuration is a separate WASM/GLSL package with a small upstream framebuffer fix applied to Hyprimate itself.

The living wallpaper uses the local timezone. To enable exact solar transitions, create `~/.config/nixonomicon/location.json` with your own latitude, longitude and IANA timezone; no geolocation request is made. Until then, the wallpaper uses local-clock approximation (06:00 dawn, 07:00 day, 18:00 dusk, 19:00 night). The legacy `omarchy-seasonal/config.json` location is also recognised.

```json
{"latitude": 51.5074, "longitude": -0.1278, "timezone": "Europe/London"}
```

## Locking

Hyprlock is the conservative default on a fresh install. After confirming the native secure Quickshell locker works with your actual account password, run `nixonomicon-lock-enable` to enrol it. `nixonomicon-lock-mode fallback` returns to Hyprlock. The private scene snapshot can be disabled with `nixonomicon.resumeSnapshot = false;`; manual pre-lock fade and fault animation also have separate options. No screenshot is displayed by the native locker before authentication succeeds. The existing LUKS configuration is not changed by the optional Plymouth theme.

## Upstream and maintenance

The host plugin is pinned to [Hyprimate](https://github.com/JustinBacher/hyprimate); the portable Smoke derivative is described in [`effects/conjuration/README.md`](effects/conjuration/README.md). Hyprimate's upstream source is Apache-2.0; the relevant licence is included in `LICENSES/Apache-2.0.txt`, and its built effect copies upstream notices. Nixonomicon uses the repository’s existing [GNU GPL v3 licence](LICENSE); upstream Hyprimate material retains its Apache-2.0 notices. See [NixSeason](https://github.com/Itrekr/NixSeason) for the earlier desktop configuration and [Zen browser flake](https://github.com/0xc000022070/zen-browser-flake) for browser packaging. No bundled font files are included; fonts are package dependencies.

See [`TESTING.md`](TESTING.md) for what has actually been checked. Hardware, full Nix build and clean-session tests are required before considering this a stable release.
