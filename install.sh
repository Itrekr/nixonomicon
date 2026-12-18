#!/usr/bin/env bash
# Nixonomicon public installer. No partitioning or bootloader replacement; autologin is explicit opt-in.
set -euo pipefail
release=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
usage() { cat <<'HELP'
Usage: nix run github:Itrekr/nixonomicon -- install [options]
       bash install.sh install [options]
Options:
  --build-only           Stage and build without switching the running system
  --framework-13-pro     Opt in to the Framework 13 Pro Intel profile
  --vm                   Opt in to KVM guest support (auto-detected in KVM)
  --resolution WxH[@Hz]  Explicit guest mode; default is preferred
  --no-smoke             Recovery installation without the experimental effect
  --fallback-lock        Start with the static Hyprlock recovery backend
  --boot-theme           Require themed Plymouth (requires an existing systemd initrd)
  --no-boot-theme        Leave boot presentation unchanged (default: auto if compatible)
  --autologin            Log in once at boot; only for manually unlocked LUKS root
  --tty                  Do not enable greetd; log in on a TTY and start-hyprland
HELP
}
case "${1:-install}" in
  install) if (( $# )); then shift; fi;;
  help|--help|-h) usage; exit 0;;
  *) usage >&2; exit 2;;
esac
build_only=false; framework=false; vm=false; smoke=true; lock_backend=animated; boot_theme=auto; greeter=true; autologin=false; resolution=preferred
if systemd-detect-virt --vm --quiet; then
  if [[ $(systemd-detect-virt --vm) =~ ^(kvm|qemu)$ ]]; then vm=true; fi
fi
while (( $# )); do
  case "$1" in
    --build-only) build_only=true;;
    --framework-13-pro) framework=true;;
    --vm) vm=true;;
    --no-smoke) smoke=false;;
    --fallback-lock) lock_backend=fallback;;
    --boot-theme) boot_theme=on;;
    --no-boot-theme) boot_theme=off;;
    --autologin) autologin=true;;
    --tty) greeter=false;;
    --resolution)
      shift
      [[ ${1:-} =~ ^[0-9]{3,5}x[0-9]{3,5}(@[0-9]{2,3}(\.[0-9]+)?)?$ ]] || { echo 'Invalid resolution; expected e.g. 1920x1200@60.' >&2; exit 2; }
      resolution=$1;;
    --help|-h) usage; exit 0;;
    *) echo "Unknown argument: $1" >&2; exit 2;;
  esac
  shift
done
[[ $EUID != 0 && $(uname -m) == x86_64 ]] || { echo 'Run from your existing normal administrator account on x86_64 NixOS.' >&2; exit 1; }
. /etc/os-release
[[ ${ID:-} == nixos && ${VERSION_ID:-} == 26.11 ]] || { echo 'This release candidate targets NixOS 26.11. No changes made.' >&2; exit 1; }
user=$(id -un)
[[ $user =~ ^[a-z_][a-z0-9_-]*$ ]] || { echo 'Unsupported user name.' >&2; exit 1; }
if $framework && $vm; then echo 'Framework physical hardware and VM profiles are mutually exclusive.' >&2; exit 2; fi
if [[ $resolution != preferred ]] && ! $vm; then echo '--resolution is for the VM profile. Configure other monitors in the local Nix configuration.' >&2; exit 2; fi
if $autologin; then
  if ! $greeter; then echo '--autologin requires greetd; do not combine it with --tty.' >&2; exit 2; fi
  root_source=$(findmnt --noheadings --output SOURCE --target /)
  root_source=${root_source%%\[*}
  if [[ ! -b $root_source ]] || ! lsblk --inverse --noheadings --raw --output TYPE -- "$root_source" | grep -qw crypt; then
    echo '--autologin requires an encrypted root device; cannot establish encryption of the running root. No changes made.' >&2
    exit 2
  fi
  printf '%s\n' 'Autologin requested. Enable this only if every cold boot requires authenticated disk unlock; a crypt device does not prove manual authentication.'
fi
base=/etc/nixos
candidate=/etc/nixonomicon
[[ ! -e $candidate && ! -L $candidate ]] || { echo "Candidate already exists at $candidate. Inspect it; refusing to overwrite. For rebuilds use nix-switch." >&2; exit 1; }
[[ ! -e $base/flake.nix && ! -L $base/flake.nix ]] || { echo 'Existing flake installation: import nixosModules.default manually. No changes made.' >&2; exit 1; }
for f in configuration.nix hardware-configuration.nix; do
  [[ -f $base/$f && ! -L $base/$f ]] || { echo "Expected regular file $base/$f." >&2; exit 1; }
done
# Fail closed on common non-minimal configurations and secret-bearing settings.
# This conservative guard is not a complete Nix parser or a credential scanner.
python3 "$release/scripts/check-base.py" "$base"
printf 'Installing Nixonomicon for %s (KVM: %s, Framework: %s, effects: %s).\n' "$user" "$vm" "$framework" "$smoke"
printf 'Original configuration remains at %s. Managed configuration: %s.\n' "$base" "$candidate"
# Stage in a new private root-owned directory. Never copy a public checkout's
# local/ or .git data; never copy the host's local files back to that checkout.
sudo install -d -m 0700 "$candidate" "$candidate/local"
for f in flake.nix default.nix home.nix zen.nix shell.nix VERSION LICENSE LICENSES README.md TESTING.md install.sh assets boot config effects locker modules profiles scripts wallpaper; do
  sudo cp -a "$release/$f" "$candidate/"
done
if [[ -f $release/flake.lock ]]; then sudo cp -a "$release/flake.lock" "$candidate/"; fi
sudo chmod u+rwX "$candidate" "$candidate/flake.nix"
if sudo test -f "$candidate/flake.lock"; then sudo chmod u+rw "$candidate/flake.lock"; fi
for f in configuration.nix hardware-configuration.nix; do
  sudo install -m 0600 "$base/$f" "$candidate/local/$f"
done
printf '{ ... }: { nixonomicon = { enable = true; user = "%s"; managedInstall = true; loginManager = %s; autologin = %s; smoke.enable = %s; lockBackend = "%s"; bootTheme = "%s"; display.mode = "%s"; }; }\n' "$user" "$greeter" "$autologin" "$smoke" "$lock_backend" "$boot_theme" "$resolution" | sudo tee "$candidate/local/host.nix" >/dev/null
sudo chmod 600 "$candidate/local/host.nix"
sudo chown -R root:root "$candidate"
if $framework; then sudo install -m 0600 /dev/null "$candidate/local/framework-13-pro"; fi
if $vm; then sudo install -m 0600 /dev/null "$candidate/local/kvm"; fi
flake="path:$candidate#desktop"
# Pin all transitive inputs locally and never auto-upgrade on activation.
sudo nix --extra-experimental-features 'nix-command flakes' flake lock "path:$candidate"
sudo env NIX_CONFIG='experimental-features = nix-command flakes' nixos-rebuild build --flake "$flake" --no-write-lock-file
if $build_only; then
  printf 'Build succeeded. Activate with: sudo env NIX_CONFIG="experimental-features = nix-command flakes" nixos-rebuild switch --flake %q --no-write-lock-file\n' "$flake"
else
  sudo env NIX_CONFIG='experimental-features = nix-command flakes' nixos-rebuild switch --flake "$flake" --no-write-lock-file
  if $autologin; then
    printf '\nActivated. Reboot, unlock the encrypted root and the initial desktop session will start. Logout returns to the password greeter.\n'
  else
    printf '\nActivated. Save work, then reboot and sign in with your existing password.\n'
  fi
  if ! $greeter; then echo 'From a TTY, run start-hyprland after signing in.'; fi
  if [[ $lock_backend == animated ]]; then
    echo 'Animated locking is enabled. Save work and test Super+Ctrl+L with your account password before relying on idle/suspend locking.'
    echo 'Recovery: nixonomicon-lock-mode fallback (also works from a TTY).'
  fi
  echo 'Future rebuilds: nix-switch'
fi
printf 'Edit %s/local/configuration.nix and %s/local/host.nix for future changes.\n' "$candidate" "$candidate"
printf 'Recovery: select the previous NixOS generation at boot, or use sudo nixos-rebuild switch --rollback.\n'
