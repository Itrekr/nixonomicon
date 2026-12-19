# Nixonomicon

A living, esoteric Hyprland desktop for NixOS. The machine is the atmosphere: the eye, the ocean, the heavens and the runes respond to what the system is doing.

<p align="center">
  <img src="docs/media/seal-demo.gif" alt="Animated eye seal closing and opening in the night and day palettes" width="720">
</p>

<p align="center"><em>Animated artwork preview — rendered from the shipped lock-screen assets, not a native screen recording.</em></p>

## The experience

- **Living wallpaper:** tides, CPU and memory activity, VPN eye, seasonal and lunar marks, storage, notifications and animated update runes.
- **The seal:** animated session lock with an incorrect-password fault effect and an authenticated return to the desktop.
- **Conjuration:** smoke as windows appear, disappear, move and reshape.
- **The bezel:** integrated Quickshell launcher, session controls, workspaces, sound and notifications.
- **The essentials:** Kitty, Zen Browser, Git-aware Zsh, Caps Lock as Escape, and keyboard-driven tiling.
- **Malleus:** an original Argent Carbon Spicetify theme, with a faded alchemical serpent engraving, genuine blackletter and letterpress typography, engraved cover frames and a fully opaque client. [Theme documentation and preview](docs/spicetify/README.md).

![Day, twilight and night artwork](docs/media/palettes.png)

<details>
<summary>Preview the encrypted boot artwork</summary>

<p align="center">
  <img src="docs/media/boot-demo.gif" alt="Illustrative LUKS theme with animated ocean, opening seal and runic progress" width="720">
</p>

Rendered from the actual Plymouth sprite assets; this is an artwork preview, not a recording of an encrypted boot. The boot theme is automatically enabled when the initrd is enabled.

</details>

The [interactive desktop preview](wallpaper/index.html) and [lock artwork preview](lock-preview.html) can be opened locally in a browser. These are visual simulations, not secure lockers. Native smoke, bezel and boot recordings are planned once captured from the running system.

**v1.3.1 public installation candidate.** The visual experience is enabled by default; native clean-install and hardware qualification remain in progress.

## Install

Start with a working minimal **x86_64 NixOS 26.11** installation (ordinary `/etc/nixos/configuration.nix` and `hardware-configuration.nix`), network connectivity, sufficient free disk space and a normal user with sudo access. Do not run this as root, on another Linux distribution, or on a machine that already has a managed desktop/flake configuration. Use a disposable VM for the first test. The installer does not repartition, alter encryption or change your account password.

Review [`install.sh`](install.sh), [`flake.nix`](flake.nix) and the [module](default.nix), then run as the existing desktop user:

```bash
nix --extra-experimental-features 'nix-command flakes' run --no-write-lock-file github:Itrekr/nixonomicon -- install
```

Reboot after successful activation and log in using your normal username and password. Greetd starts Hyprland with the live wallpaper, bezel, animated locker, Conjuration and update effects enabled. No autologin is configured by default. Save work and test the first animated lock (Super+Ctrl+L) and unlock with your own password before relying on idle or suspend locking. The installer uses your existing account rather than creating a separate `nixonomicon` test account. Home Manager backs up conflicting files with the `.nixonomicon-backup` suffix; pre-existing backups or incompatible configurations may stop activation and require review.

Optional installation profiles and arguments:

```bash
# Framework 13 Pro, Intel Core Ultra Series 3 (physical laptop only)
nix --extra-experimental-features 'nix-command flakes' run --no-write-lock-file github:Itrekr/nixonomicon -- install --framework-13-pro
# KVM (auto-detected; explicit option for a guest)
nix --extra-experimental-features 'nix-command flakes' run --no-write-lock-file github:Itrekr/nixonomicon -- install --vm
# Build first without activating
nix --extra-experimental-features 'nix-command flakes' run --no-write-lock-file github:Itrekr/nixonomicon -- install --build-only
```

`--resolution WIDTHxHEIGHT[@HZ]` pins a VM display mode; use a mode advertised by the guest. `--no-smoke` omits the experimental Hyprimate plugin, `--tty` omits greetd, `--fallback-lock` selects static Hyprlock, and `--no-boot-theme` leaves boot presentation unchanged. Plymouth artwork is automatically enabled when the initrd is enabled; `--boot-theme` explicitly requires an enabled initrd. The pinned NixOS release uses systemd initrd exclusively. Explicit host Plymouth settings are respected. The Framework and VM profiles are mutually exclusive. See [`docs/KVM.md`](docs/KVM.md).

The installer checks for a standard minimal configuration and rejects common nonstandard imports, existing desktop/login configurations and credential-bearing settings. This is a conservative preflight, not a full Nix parser or secret scanner. If your configuration is not standard, import `nixonomicon.nixosModules.default` into your own flake instead, set `nixonomicon.enable = true;` and `nixonomicon.user = "your-existing-user";`, and review `loginManager` and hardware options. The module includes Home Manager; resolve any existing duplicate/conflicting declarations manually. Keep private config out of the public checkout.

## Encrypted boot experience

For a fresh NixOS installation with passphrase-protected LUKS root and a systemd initrd, the boot artwork is enabled automatically. Opt in to one-time post-unlock autologin if appropriate:

```bash
nix --extra-experimental-features 'nix-command flakes' run --no-write-lock-file github:Itrekr/nixonomicon -- install --autologin
```

Append `--vm --resolution 1920x1200@60` for the KVM test, or `--framework-13-pro` for the supported physical laptop. The theme uses Plymouth in the existing systemd initrd; it does not change LUKS keys or disk layout. `--autologin` uses greetd's initial session once per service start; logout goes to the normal password greeter. The installer checks that the running root has a crypt device in its block ancestry; the module also requires configured initrd LUKS devices. Neither test establishes that unlock actually requires a human-entered passphrase. Do not opt in if you use unattended disk unlocking or if other people can access the running machine. Retain the normal account password for sudo and locking.

Follow the [encrypted boot test guide](docs/ENCRYPTED-BOOT.md). These options have not yet been qualified together in a fresh VM.

## Configuration and updates

The managed source and copied machine configuration live in `/etc/nixonomicon` (root-owned); your original `/etc/nixos` files remain untouched. Edit `/etc/nixonomicon/local/configuration.nix` for machine settings and `/etc/nixonomicon/local/host.nix` for Nixonomicon settings. Do not publish `local/` or copy it to GitHub. Host-specific configuration is evaluated into the Nix store as with normal flake installations; never put secrets there.

```bash
nix-switch
# Equivalent:
sudo nixos-rebuild switch --flake path:/etc/nixonomicon#desktop --no-write-lock-file
```

Nixonomicon displays update activity during real rebuilds and supported Nix operations. `nix-switch` rebuilds the staged local source; it does not fetch new Nixonomicon releases from GitHub. Direct input URLs are immutable Git revisions. The installer generates a local lock file; future dependency upgrades require deliberately updating those revisions and qualifying the new combination. `nix flake update` alone will not move a commit-pinned input. The public checkout does not contain a generated lock yet.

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
- Conjuration is selected automatically in each fresh session; standard Hyprland animations are used if activation fails. `nixonomicon-effects status`, `diagnose`, `on`, `off`, `profile auto|compat|full` control the renderer. Explicit `off` persists; fresh graphical sessions automatically attempt activation otherwise. Conjuration is a separate WASM/GLSL package with a small upstream framebuffer fix applied to Hyprimate itself.

The living wallpaper uses the local timezone. To enable exact solar transitions, create `~/.config/nixonomicon/location.json` with your own latitude, longitude and IANA timezone; no geolocation request is made. Until then, the wallpaper uses local-clock approximation (06:00 dawn, 07:00 day, 18:00 dusk, 19:00 night). The legacy `omarchy-seasonal/config.json` location is also recognised.

```json
{"latitude": 51.5074, "longitude": -0.1278, "timezone": "Europe/London"}
```

## Locking

The animated Quickshell locker is the default from the very first lock — no manual enrolment needed. It still uses the system PAM service and the compositor's secure session-lock protocol. Hyprlock remains available as a persistent recovery choice:

```bash
nixonomicon-lock-mode status
nixonomicon-lock-mode fallback  # also usable from a TTY, before another lock
nixonomicon-lock-enable         # verify a native lock/unlock, then select animated
```

On a new installation, first save work and verify the animated lock/unlock while at the machine. Do not rely on an untested locker for unattended idle/suspend use. If native locking fails, recover the graphical session via a TTY or reboot; the wrapper deliberately never starts a second locker after attempting a native session lock. A missing native PAM service is detected before lock acquisition and selects Hyprlock. The legacy absence of the enrolment marker was ambiguous; users who explicitly want the static locker should select fallback again after upgrading from v1.3.0.

The private scene snapshot can be disabled with `nixonomicon.resumeSnapshot = false;`; manual pre-lock fade and fault animation are enabled by default and have separate options. No private screenshot is displayed by the native locker before PAM authentication succeeds. The theme does not change any LUKS configuration.

## Upstream and maintenance

The host plugin is pinned to [Hyprimate](https://github.com/JustinBacher/hyprimate); the portable Smoke derivative is described in [`effects/conjuration/README.md`](effects/conjuration/README.md). Hyprimate's upstream source is Apache-2.0; the relevant licence is included in `LICENSES/Apache-2.0.txt`, and its built effect copies upstream notices. Nixonomicon uses the repository’s existing [GNU GPL v3 licence](LICENSE); upstream Hyprimate material retains its Apache-2.0 notices. See [NixSeason](https://github.com/Itrekr/NixSeason) for the earlier desktop configuration and [Zen browser flake](https://github.com/0xc000022070/zen-browser-flake) for browser packaging. No bundled font files are included; fonts are package dependencies.

See [`TESTING.md`](TESTING.md) for what has actually been checked. Hardware, full Nix build and clean-session tests are required before considering this a stable release.
