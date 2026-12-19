{ config, lib, pkgs, nixonomiconHyprimateSrc, nixonomiconConjurationSrc, ... }:
let
  cfg = config.nixonomicon.smoke;
  # The host and the independently pinned effect share a build recipe/toolchain,
  # but only the portable guest receives Nixonomicon's artistic changes.
  packageFrom = source: ((import "${source}/flake.nix").outputs {
    hyprland.packages.x86_64-linux.hyprland = config.programs.hyprland.package;
    nixpkgs = pkgs.path;
  }).packages.x86_64-linux.hyprimate;
  plugin = (packageFrom nixonomiconHyprimateSrc).overrideAttrs (old: {
    # Upstream bug fix 7facf43 only. Remove this when upgrading the engine.
    patches = (old.patches or []) ++ [ ./patches/hyprimate-mapped-blur.patch ];
  });
  makeEffect = compatibility: import ../effects/conjuration {
    inherit lib compatibility;
    source = nixonomiconConjurationSrc;
    recipePackage = packageFrom nixonomiconConjurationSrc;
  };
  full = makeEffect false;
  compat = makeEffect true;
  makeLua = name: effect: grid: blur: pkgs.writeText "nixonomicon-conjuration-${name}.lua"
    (builtins.replaceStrings
      [ "@conjuration_effect@" "@conjuration_grid@" "@conjuration_blur@" ]
      [ "${effect}/effect.json" grid blur ]
      (builtins.readFile ./smoke.lua));
  fullLua = makeLua "full" full "320" "true";
  # VM compatibility intentionally used to disable all compositor blur.
  # A glass-enabled Malleus needs the native blur pass to remain active across
  # Conjuration startup and reload. Keep the smaller VM simulation grid.
  malleusGlass = (config.nixonomicon.spotify.enable or false)
    && (config.nixonomicon.spotify.blur or false);
  compatLua = makeLua "compat" compat "224" (if malleusGlass then "true" else "false");
  effects = pkgs.writeShellApplication {
    name = "nixonomicon-effects";
    runtimeInputs = [ config.programs.hyprland.package pkgs.coreutils pkgs.gnugrep pkgs.util-linux pkgs.systemd ];
    text = ''
      dir="''${XDG_STATE_HOME:-$HOME/.local/state}/nixonomicon"
      mkdir -p "$dir"; chmod 700 "$dir"
      exec 9>"$dir/effects.guard"
      action="''${1:-status}"
      # Plugin loading can trigger a configuration reload. Do not deadlock or
      # try to load a second plugin from its reload callback.
      if [ "$action" = reload ]; then flock -n 9 || exit 0; else flock 9; fi
      live() { [ -n "''${HYPRLAND_INSTANCE_SIGNATURE:-}" ] && hyprctl version >/dev/null 2>&1; }
      loaded() { live && hyprctl plugin list 2>/dev/null | grep -qi hyprimate; }
      requested_profile() {
        local selected
        selected=$(cat "$dir/smoke-profile" 2>/dev/null || echo auto)
        case "$selected" in auto|compat|full) printf '%s\n' "$selected" ;; *) echo auto ;; esac
      }
      resolved_profile() {
        local selected
        selected=$(requested_profile)
        if [ "$selected" = auto ]; then
          if systemd-detect-virt --vm --quiet; then echo compat; else echo full; fi
        else printf '%s\n' "$selected"; fi
      }
      disable_live() {
        if loaded; then
          hyprctl eval 'hl.config({ plugin = { hyprimate = { window = { enabled = false }, workspace = { enabled = false } } } })' >/dev/null || true
        fi
        if live; then
          hyprctl eval 'hl.config({ decoration = { blur = { enabled = true } }, misc = { animate_manual_resizes = false, animate_mouse_windowdragging = false } })' >/dev/null || true
        fi
      }
      # Each fresh compositor session gets one automatic activation attempt.
      # Old recovery markers are not a permanent opt-out; explicit off is.
      session="''${HYPRLAND_INSTANCE_SIGNATURE:-}"
      case "$action" in
        status)
          printf 'Requested: '; if [ -f "$dir/smoke-disabled" ]; then echo native; else echo conjuration; fi
          printf 'Profile: %s (%s)\n' "$(requested_profile)" "$(resolved_profile)"
          printf 'Applied: '; cat "$dir/effects-status" 2>/dev/null || echo not-yet-applied
          if [ -f "$dir/smoke-load-pending" ]; then echo 'Previous activation was interrupted; a fresh session retries automatically (or run nixonomicon-effects on).'; fi
          exit 0 ;;
        diagnose)
          printf 'Requested profile: %s (%s)\n' "$(requested_profile)" "$(resolved_profile)"
          printf 'Applied: '; cat "$dir/effects-status" 2>/dev/null || true
          printf 'Virtualisation: '; systemd-detect-virt || true
          if ! live; then echo 'No active Hyprland session.'; exit 0; fi
          printf '\nHyprland version and loaded plugins:\n'; hyprctl version || true; hyprctl plugin list || true
          printf '\nConfiguration errors:\n'; hyprctl configerrors || true
          if [ -f "$dir/effects-last-error" ]; then
            printf '\nLast activation error:\n'; cat "$dir/effects-last-error"
          fi
          printf '\nEffective options:\n'
          for option in decoration:blur:enabled decoration:blur:size decoration:blur:passes decoration:blur:new_optimizations misc:animate_manual_resizes plugin:hyprimate:window:enabled plugin:hyprimate:window:movement:enabled plugin:hyprimate:window:open:effect plugin:hyprimate:window:close:effect plugin:hyprimate:window:move:effect plugin:hyprimate:window:resize:effect; do
            printf '%s\n' "$option"; hyprctl getoption "$option" || true
          done
          printf '\nRecent renderer messages (enable trace before reproducing for a larger log):\n'
          { log="''${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/hypr/$HYPRLAND_INSTANCE_SIGNATURE/hyprland.log"
            if [ -r "$log" ]; then tail -n 3000 "$log"; fi
            timeout 3 hyprctl rollinglog 2>/dev/null || true
          } | grep -Ei 'hyprimate|framebuffer|shader|transform.*(fail|reject)|capture.*(fail|reject)' | tail -n 120 || true
          exit 0 ;;
        trace|trace-off)
          if ! live; then echo 'Run this inside Hyprland.' >&2; exit 1; fi
          if [ "$action" = trace ]; then
            hyprctl eval 'hl.config({ debug = { disable_logs = false } })'
            echo 'Reproduce the problem, then run nixonomicon-effects diagnose and trace-off.'
          else hyprctl eval 'hl.config({ debug = { disable_logs = true } })'; fi
          exit 0 ;;
        profile)
          case "''${2:-}" in auto|compat|full) printf '%s\n' "$2" > "$dir/smoke-profile" ;; *) echo 'Usage: nixonomicon-effects profile auto|compat|full' >&2; exit 2 ;; esac ;;
        off) touch "$dir/smoke-disabled" ;;
        on) rm -f "$dir/smoke-disabled" "$dir/smoke-load-pending" "$dir/effects-failed-session" ;;
        start)
          if [ -n "$session" ] && [ "$(cat "$dir/smoke-load-pending" 2>/dev/null || true)" != "$session" ]; then
            rm -f "$dir/smoke-load-pending"
          fi ;;
        reload)
          loaded || exit 0
          if [ -n "$session" ] && [ "$(cat "$dir/effects-failed-session" 2>/dev/null || true)" = "$session" ]; then exit 0; fi ;;
        *) echo 'Usage: nixonomicon-effects on|off|status|diagnose|trace|trace-off|profile auto|compat|full' >&2; exit 2 ;;
      esac
      if [ -f "$dir/smoke-disabled" ]; then
        disable_live
        echo 'native (explicitly disabled)' > "$dir/effects-status"; exit 0
      fi
      if [ -f "$dir/smoke-load-pending" ]; then
        disable_live
        echo 'native (interrupted activation in this session)' > "$dir/effects-status"; exit 0
      fi
      if [ "$action" = start ] && [ -n "$session" ] && [ "$(cat "$dir/effects-failed-session" 2>/dev/null || true)" = "$session" ]; then exit 0; fi
      if [ "$action" = start ] && [ -n "$session" ]; then
        for _ in $(seq 1 25); do
          if live; then break; fi
          sleep 0.2
        done
      fi
      if ! live; then echo 'Configuration saved for next graphical session.'; exit 0; fi
      ${if cfg.enable then ''
        selected=$(resolved_profile)
        if [ "$selected" = compat ]; then lua=${compatLua}; else lua=${fullLua}; fi
        # Never unload/reload a live plugin; a failed load is not retried blindly.
        printf '%s\n' "$session" > "$dir/smoke-load-pending"
        if ! loaded; then
          hyprctl eval 'hl.config({ decoration = { wobble = { enabled = false } } })' >/dev/null || true
          if ! timeout 45 hyprctl plugin load ${plugin}/lib/hyprimate.so || ! loaded; then
            disable_live
            printf '%s\n' "$session" > "$dir/effects-failed-session"
            rm -f "$dir/smoke-load-pending"
            echo 'native (plugin load failed)' > "$dir/effects-status"; exit 1
          fi
        fi
        # Lua can begin with a comment (--); terminate hyprctl option parsing.
        configuration_failed() {
          printf '%s\n' "$result" > "$dir/effects-last-error"
          printf '%s\n' "$result" >&2
          disable_live
          printf '%s\n' "$session" > "$dir/effects-failed-session"
          rm -f "$dir/smoke-load-pending"
          echo 'native (configuration failed)' > "$dir/effects-status"
          exit 1
        }
        result=$(hyprctl eval -- "$(cat "$lua")" 2>&1) || configuration_failed
        if [ "$result" != ok ]; then configuration_failed; fi
        rm -f "$dir/smoke-load-pending" "$dir/effects-last-error" "$dir/effects-failed-session"
        printf 'conjuration (%s; standalone effect; bottom route; fast settling; held and layout motion)\n' "$selected" > "$dir/effects-status"
      '' else ''
        disable_live
        echo 'native (plugin not built)' > "$dir/effects-status"
      ''}
    '';
  };
in {
  options.nixonomicon.smoke.enable = lib.mkOption {
    type = lib.types.bool; default = true;
    description = "Build Hyprimate and the independently packaged Conjuration window effect.";
  };
  config = lib.mkIf config.nixonomicon.enable {
    home-manager.users.${config.nixonomicon.user}.home.packages = [ effects ];
  };
}
