{ config, lib, pkgs, ... }:
let
  cfg = config.nixonomicon;
  python = pkgs.python3.withPackages (p: [ p.pygobject3 p.pycairo p.astral ]);
  assets = pkgs.runCommand "nixonomicon-wallpaper-assets" {} ''
    mkdir -p $out
    cp -r ${../wallpaper}/. $out/
  '';
  locker = pkgs.runCommand "nixonomicon-locker-assets" { nativeBuildInputs = [ pkgs.qt6.qtshadertools ]; } ''
    mkdir -p $out
    cp -r ${../locker}/. $out/
    cp ${../wallpaper/transition.py} $out/transition.py
    # Qt 6 requires precompiled shader packages, not inline GLSL.
    qsb="$(command -v qsb || true)"
    if [ -z "$qsb" ]; then qsb="$(find -L ${pkgs.qt6.qtshadertools} ${lib.getDev pkgs.qt6.qtshadertools} -type f -name qsb -print -quit)"; fi
    test -n "$qsb"
    "$qsb" --glsl "100es,120,150" -o "$out/fault.frag.qsb" "$out/fault.frag"
  '';
  host = pkgs.stdenvNoCC.mkDerivation {
    pname = "nixonomicon-wallpaper-host"; version = "1.0";
    dontUnpack = true;
    nativeBuildInputs = [ pkgs.gobject-introspection pkgs.wrapGAppsHook3 ];
    buildInputs = [ pkgs.gtk3 pkgs.gtk-layer-shell pkgs.webkitgtk_4_1 pkgs.glib-networking ];
    installPhase = ''
      mkdir -p $out/bin
      cat > $out/bin/nixonomicon-wallpaper-host <<'EOF'
      #!${pkgs.runtimeShell}
      exec ${python}/bin/python3 ${assets}/host.py "$@"
      EOF
      chmod +x $out/bin/nixonomicon-wallpaper-host
    '';
  };
  start = pkgs.writeShellApplication {
    name = "nixonomicon-start";
    runtimeInputs = [ pkgs.systemd ];
    text = ''
      : "''${WAYLAND_DISPLAY:?Run inside your Hyprland session}"
      : "''${HYPRLAND_INSTANCE_SIGNATURE:?Run inside your Hyprland session}"
      rm -f "$XDG_RUNTIME_DIR/nixonomicon-locked" "$XDG_RUNTIME_DIR/nixonomicon-freeze"
      systemctl --user import-environment WAYLAND_DISPLAY HYPRLAND_INSTANCE_SIGNATURE XDG_RUNTIME_DIR
      systemctl --user restart nixonomicon-telemetry.service
      systemctl --user restart nixonomicon-wallpaper.service
    '';
  };
  stop = pkgs.writeShellScriptBin "nixonomicon-stop" ''
    exec ${pkgs.systemd}/bin/systemctl --user stop nixonomicon-wallpaper.service nixonomicon-telemetry.service
  '';
  event = pkgs.writeShellScriptBin "nixonomicon-event" ''
    exec ${pkgs.python3}/bin/python3 ${assets}/event.py "$@"
  '';
  updateEvent = pkgs.writeShellScriptBin "nixonomicon-update-event" ''
    exec ${pkgs.python3}/bin/python3 ${assets}/update_activity.py "$@"
  '';
  lockPreview = pkgs.writeShellScriptBin "nixonomicon-lock-preview" ''
    exec ${pkgs.quickshell}/bin/quickshell -p ${locker}/preview.qml
  '';
  renderLock = pkgs.writeShellApplication {
    name = "nixonomicon-render-lock";
    text = ''
      : "''${XDG_RUNTIME_DIR:?No user session}"
      case "''${1:-}" in
        locked) touch "$XDG_RUNTIME_DIR/nixonomicon-locked" ;;
        unlocked) rm -f "$XDG_RUNTIME_DIR/nixonomicon-locked" ;;
        *) exit 2 ;;
      esac
    '';
  };
  fallbackDark = pkgs.writeText "nixonomicon-hyprlock-dark.conf" (builtins.replaceStrings
    [ "$HOME/.config/nixonomicon/lock.png" "$HOME/.config/nixonomicon/prompt.png" ]
    [ "${../assets/lock-dark.png}" "${locker}/prompt.png" ]
    (builtins.readFile ../config/hyprlock.conf));
  fallbackLight = pkgs.writeText "nixonomicon-hyprlock-light.conf" (builtins.replaceStrings
    [ "$HOME/.config/nixonomicon/lock.png" "$HOME/.config/nixonomicon/prompt.png" "202021ff" "e4e1d8ff" "77746eff" "bdbab1ff" ]
    [ "${../assets/lock-light.png}" "${locker}/prompt-light.png" "f4f4f1ff" "222222ff" "777775ff" "555553ff" ]
    (builtins.readFile ../config/hyprlock.conf));
  fallbackTwilight = pkgs.writeText "nixonomicon-hyprlock-twilight.conf" (builtins.replaceStrings
    [ "$HOME/.config/nixonomicon/lock.png" "202021ff" "e4e1d8ff" "77746eff" "bdbab1ff" ]
    [ "${../assets/lock-twilight.png}" "41404aff" "ded8d9ff" "aaa1adff" "ded8d9ff" ]
    (builtins.readFile ../config/hyprlock.conf));
  lockPolicy = builtins.readFile ../scripts/lock-policy.sh;
  # Both modes share one guard. Never start a second locker after a native
  # failure: the compositor may still hold a secure session lock.
  safeLock = pkgs.writeShellApplication {
    name = "nixonomicon-lock";
    runtimeInputs = [ pkgs.hyprlock pkgs.util-linux pkgs.systemd pkgs.quickshell pkgs.curl pkgs.glib pkgs.coreutils pkgs.gnugrep pkgs.grim pkgs.hyprland ];
    text = ''
      : "''${XDG_RUNTIME_DIR:?No graphical user session}"
      umask 077
      exec 9>"$XDG_RUNTIME_DIR/nixonomicon-lock.guard"
      flock -n 9 || { if [ "''${1:-}" = --enroll ]; then echo "A locker is already running." >&2; exit 75; else exit 0; fi; }
      rm -f "$XDG_RUNTIME_DIR/nixonomicon-freeze"
      export NIXONOMICON_THEME=${lib.escapeShellArg cfg.theme}
      export NIXONOMICON_PORT=${toString cfg.port}
      export NIXONOMICON_MANUAL_FADE=0
      if [ "''${1:-}" = --manual ]; then
        export NIXONOMICON_MANUAL_FADE=${if cfg.manualLockFade then "1" else "0"}
      fi
      export NIXONOMICON_FAULT_SHOCK=${if cfg.faultShock then "1" else "0"}
      export NIXONOMICON_SYSTEM_DARK=0
      if [ "$(gsettings get org.gnome.desktop.interface color-scheme 2>/dev/null || true)" = "'prefer-dark'" ]; then
        export NIXONOMICON_SYSTEM_DARK=1
      fi
      export PYTHONTZPATH=${pkgs.tzdata}/share/zoneinfo
      if ! NIXONOMICON_SOLAR_PHASE="$(${python}/bin/python3 ${assets}/ambient.py)"; then
        NIXONOMICON_SOLAR_PHASE=night
      fi
      case "$NIXONOMICON_SOLAR_PHASE" in dawn|day|dusk|night) ;; *) NIXONOMICON_SOLAR_PHASE=night ;; esac
      export NIXONOMICON_SOLAR_PHASE
      dark=0
      twilight=0
      case "$NIXONOMICON_THEME" in
        dark|night) dark=1 ;;
        dawn|dusk) twilight=1 ;;
        system) dark=$NIXONOMICON_SYSTEM_DARK ;;
        auto) case "$NIXONOMICON_SOLAR_PHASE" in night) dark=1 ;; dawn|dusk) twilight=1 ;; esac ;;
      esac
      log="$XDG_RUNTIME_DIR/nixonomicon-lock.log"
      ${lockPolicy}
      dir="$HOME/.config/nixonomicon"
      backend=$(nixonomicon_lock_backend "$dir" ${lib.escapeShellArg cfg.lockBackend})
      case "''${1:-}" in
        --animated|--enroll) backend=animated ;;
        --fallback) backend=fallback ;;
        --manual|"") ;;
        *) echo "Unknown lock argument: $1" >&2; exit 2 ;;
      esac
      # Check prerequisites before attempting a native session lock.
      # Never attempt a second locker after Quickshell has been launched.
      if [ "$backend" = animated ] && [ ! -r /etc/pam.d/nixonomicon-lock ]; then
        case "''${1:-}" in
          --animated|--enroll) echo 'Missing PAM service; use --fallback' >&2; exit 1 ;;
        esac
        echo 'Native PAM service unavailable; selecting Hyprlock before lock acquisition.' >&2
        backend=fallback
      fi
      if [ "$backend" = animated ]; then
        printf '%s\n' 'Nixonomicon: animated Quickshell locker' > "$log"
        # No fallback after an attempted secure lock: the compositor may still own it.
        # Private, short-lived pre-lock capture. Keep it outside the Nix store and
        # never show its pixels before PAM success. The guard serializes cleanup.
        for old in "$XDG_RUNTIME_DIR"/nixonomicon-scene.*; do
          if [ -d "$old" ]; then rm -rf -- "$old" || true; fi
        done
        rm -f "$XDG_RUNTIME_DIR/nixonomicon-freeze"
        export NIXONOMICON_SCENES='{}'
        if scene_dir=$(mktemp -d "$XDG_RUNTIME_DIR/nixonomicon-scene.XXXXXXXX"); then
          trap 'rm -f -- "$XDG_RUNTIME_DIR/nixonomicon-freeze"; rm -rf -- "$scene_dir"' EXIT
          printf '%s\n' "$(basename "$scene_dir")" > "$XDG_RUNTIME_DIR/nixonomicon-freeze"
          NIXONOMICON_SCENES=$(timeout -k 0.1s 1.0s ${pkgs.python3}/bin/python3 ${locker}/capture_scene.py "$scene_dir" ${if cfg.resumeSnapshot then "1" else "0"} 2>> "$log" || printf '{}')
        fi
        if [ "''${1:-}" = --enroll ]; then
          echo "Testing the native locker. Use your actual account password to unlock."
          if quickshell -p ${locker}/shell.qml >> "$log" 2>&1 && grep -Fq 'Nixonomicon: secure session confirmed; sealing' "$log" && grep -Fq 'Nixonomicon: PAM success; opening seal' "$log" && grep -Fq 'Nixonomicon: unlock animation completed' "$log"; then
            nixonomicon_set_lock_backend "$dir" animated
            echo "Native lock/unlock verified. Animated backend is now selected."
          else
            echo "Native locker was not verified. Selection unchanged. See $log" >&2
            exit 1
          fi
          exit 0
        fi
        quickshell -p ${locker}/shell.qml >> "$log" 2>&1
        exit $?
      fi
      printf '%s\n' 'Nixonomicon: fallback Hyprlock (fades only)' > "$log"
      if [ "$twilight" = 1 ]; then
        exec hyprlock -c ${fallbackTwilight} >> "$log" 2>&1
      elif [ "$dark" = 1 ]; then
        exec hyprlock -c ${fallbackDark} >> "$log" 2>&1
      else
        exec hyprlock -c ${fallbackLight} >> "$log" 2>&1
      fi
    '';
  };
  lockTest = pkgs.writeShellScriptBin "nixonomicon-lock-test" ''
    exec ${safeLock}/bin/nixonomicon-lock --animated
  '';
  lockEnable = pkgs.writeShellScriptBin "nixonomicon-lock-enable" ''
    exec ${safeLock}/bin/nixonomicon-lock --enroll
  '';
  lockMode = pkgs.writeShellApplication {
    name = "nixonomicon-lock-mode";
    runtimeInputs = [ pkgs.coreutils ];
    text = ''
      ${lockPolicy}
      dir="$HOME/.config/nixonomicon"
      case "''${1:-}" in
        animated) exec ${safeLock}/bin/nixonomicon-lock --enroll ;;
        fallback) nixonomicon_set_lock_backend "$dir" fallback; echo "Hyprlock fallback selected (fades only)." ;;
        status) nixonomicon_lock_backend "$dir" ${lib.escapeShellArg cfg.lockBackend} ;;
        *) echo 'Usage: nixonomicon-lock-mode animated|fallback|status'; exit 2 ;;
      esac
    '';
  };
  ready = pkgs.writeShellScript "nixonomicon-wait" ''
    for i in $(${pkgs.coreutils}/bin/seq 1 30); do
      ${pkgs.curl}/bin/curl -fsS --max-time 1 http://127.0.0.1:${toString cfg.port}/api/state >/dev/null && exit 0
      ${pkgs.coreutils}/bin/sleep 0.2
    done
    exit 1
  '';
  args = [ "--port" (toString cfg.port) "--theme" cfg.theme ]
    ++ lib.optionals (cfg.fps != null) [ "--fps" (toString cfg.fps) ]
    ++ lib.optional cfg.transparentWindows "--transparent";
in {
  options.nixonomicon = {
    enable = lib.mkEnableOption "Nixonomicon desktop and living wallpaper";
    port = lib.mkOption { type = lib.types.port; default = 18765; };
    theme = lib.mkOption { type = lib.types.enum [ "auto" "light" "dark" "system" "dawn" "day" "dusk" "night" ]; default = "auto"; };
    fps = lib.mkOption { type = lib.types.nullOr (lib.types.ints.between 10 120); default = null; };
    transparentWindows = lib.mkOption { type = lib.types.bool; default = true; description = "Conservative occlusion throttling for translucent Argent windows."; };
    resumeSnapshot = lib.mkOption { type = lib.types.bool; default = true; description = "Private pre-lock screenshot for the post-authentication crossfade; disable for sensitive desktops."; };
    manualLockFade = lib.mkOption { type = lib.types.bool; default = true; description = "Manual lock shortcuts fade live windows before requesting the secure lock (up to 340 ms extra); never used for idle/suspend locking."; };
    faultShock = lib.mkOption { type = lib.types.bool; default = true; description = "Single brief contrast-reversal pulse after confirmed authentication failure."; };
    storagePath = lib.mkOption { type = lib.types.str; default = "%h"; };
    lockBackend = lib.mkOption { type = lib.types.enum [ "animated" "fallback" ]; default = "animated"; description = "Default lock backend for a user without an explicit lock-mode preference."; };
    experimentalLocker = lib.mkEnableOption "manual native locker test command (not bound to idle or shortcuts)";
  };
  config = lib.mkIf cfg.enable {
    home-manager.users.${config.nixonomicon.user}.home.packages = [ start stop event updateEvent lockPreview host safeLock renderLock lockTest lockMode lockEnable ];
    # Use the system's generated PAM rules, not a bespoke password verifier.
    security.pam.services.nixonomicon-lock = { unixAuth = true; fprintAuth = false; allowNullPassword = false; };
    systemd.user.services.nixonomicon-telemetry = {
      description = "Nixonomicon system telemetry";
      partOf = [ "graphical-session.target" ];
      unitConfig.ConditionUser = cfg.user;
      serviceConfig = {
        Environment = [ "PATH=/run/current-system/sw/bin:%h/.nix-profile/bin:/etc/profiles/per-user/%u/bin" "PYTHONTZPATH=${pkgs.tzdata}/share/zoneinfo" ];
        ExecStart = "${python}/bin/python3 ${assets}/telemetry.py --port ${toString cfg.port} --storage-path ${lib.escapeShellArg cfg.storagePath}";
        Restart = "on-failure"; RestartSec = 2;
      };
    };
    systemd.user.services.nixonomicon-wallpaper = {
      description = "Nixonomicon WebKit background layer";
      partOf = [ "graphical-session.target" ];
      unitConfig.ConditionUser = cfg.user;
      requires = [ "nixonomicon-telemetry.service" ]; after = [ "nixonomicon-telemetry.service" ];
      serviceConfig = {
        Environment = [ "GDK_BACKEND=wayland" "PATH=/run/current-system/sw/bin:%h/.nix-profile/bin:/etc/profiles/per-user/%u/bin" ];
        ExecStartPre = "${ready}";
        ExecStart = "${host}/bin/nixonomicon-wallpaper-host ${lib.escapeShellArgs args}";
        Restart = "on-failure"; RestartSec = 2;
      };
    };
  };
}
