{ config, lib, pkgs, ... }:
let
  cfg = config.nixonomicon;
  malleusFonts = pkgs.runCommand "nixonomicon-malleus-fonts" {} ''
    install -d "$out/share/fonts/truetype" "$out/share/licenses/malleus-fonts"
    install -m 444 ${./config/spicetify/fonts}/*.ttf "$out/share/fonts/truetype/"
    install -m 444 ${./config/spicetify/fonts}/*-OFL.txt "$out/share/licenses/malleus-fonts/"
  '';
  display = pkgs.writeShellScriptBin "nixonomicon-display" ''
    export PATH=${config.programs.hyprland.package}/bin:$PATH
    exec ${pkgs.bash}/bin/bash ${./scripts/display.sh} "$@"
  '';
  switch = pkgs.writeShellScriptBin "nix-switch" ''
    exec sudo nixos-rebuild switch --flake path:/etc/nixonomicon#desktop --no-write-lock-file "$@"
  '';
in {
  imports = [ ./modules ./modules/smoke.nix ./boot ];
  options.nixonomicon = {
    user = lib.mkOption { type = lib.types.str; default = ""; description = "Existing local desktop account; no new account or password is created."; };
    loginManager = lib.mkOption { type = lib.types.bool; default = true; description = "Install a password-authenticated greetd login on minimal hosts."; };
    autologin = lib.mkEnableOption "one-time graphical autologin after manually unlocking encrypted root";
    display.mode = lib.mkOption { type = lib.types.str; default = "preferred"; };
    display.scale = lib.mkOption { type = lib.types.either lib.types.str lib.types.number; default = "auto"; };
    display.frameworkPanel = lib.mkOption { type = lib.types.bool; default = false; };
    vmGuest = lib.mkOption { type = lib.types.bool; default = false; };
    spotify = {
      enable = lib.mkOption {
        type = lib.types.bool;
        default = true;
        description = "Install the declarative Malleus-themed Spotify client (unfree).";
      };
      # Retain this legacy option so existing host configurations still evaluate.
      blur = lib.mkOption {
        type = lib.types.bool;
        default = false;
        description = "Deprecated compatibility setting; Malleus is always opaque and does not change compositor blur.";
      };
    };
    managedInstall = lib.mkOption { type = lib.types.bool; default = false; description = "The public installer manages /etc/nixonomicon."; };
  };
  config = lib.mkIf cfg.enable {
    assertions = [
      { assertion = cfg.user != "" && builtins.hasAttr cfg.user config.users.users; message = "Nixonomicon requires an existing local user. Set nixonomicon.user."; }
      { assertion = !cfg.autologin || (cfg.loginManager && config.boot.initrd.luks.devices != {}); message = "Nixonomicon autologin requires greetd and configured initrd LUKS devices. Only enable it with a manually unlocked encrypted root; the assertion does not prove that root is encrypted or requires a passphrase."; }
    ];
    nix.settings.experimental-features = [ "nix-command" "flakes" ];
    programs.hyprland = { enable = true; xwayland.enable = lib.mkDefault true; };
    programs.zsh.enable = true;
    # Prefer Zsh over NixOS's normal-user default, while respecting explicit host settings.
    users.users.${cfg.user}.shell = lib.mkOverride 900 pkgs.zsh;
    programs.dconf.enable = true;
    hardware.graphics.enable = lib.mkDefault true;
    security.polkit.enable = true;
    security.rtkit.enable = lib.mkDefault true;
    security.pam.services.hyprlock = {};
    services.upower.enable = true;
    services.pipewire = { enable = lib.mkDefault true; alsa.enable = lib.mkDefault true; pulse.enable = lib.mkDefault true; wireplumber.enable = lib.mkDefault true; };
    services.greetd = lib.mkIf cfg.loginManager {
      enable = true;
      useTextGreeter = true;
      restart = !cfg.autologin;
      settings = {
        default_session = {
          command = "${pkgs.tuigreet}/bin/tuigreet --time --cmd ${config.programs.hyprland.package}/bin/start-hyprland";
          user = "greeter";
        };
      } // lib.optionalAttrs cfg.autologin {
        initial_session = {
          command = "${config.programs.hyprland.package}/bin/start-hyprland";
          user = cfg.user;
        };
      };
    };
    systemd.services.greetd = lib.mkIf cfg.loginManager { after = [ "home-manager-${cfg.user}.service" ]; };
    fonts.packages = with pkgs; [ dejavu_fonts noto-fonts nerd-fonts.jetbrains-mono ] ++ lib.optional cfg.spotify.enable malleusFonts;
    environment.systemPackages = with pkgs; [ git curl jq mesa-demos display ] ++ lib.optional cfg.managedInstall switch;
    home-manager.useGlobalPkgs = true;
    home-manager.useUserPackages = true;
    home-manager.backupFileExtension = lib.mkDefault "nixonomicon-backup";
    home-manager.users.${cfg.user} = {
      imports = [ ./home.nix ];
      home.username = cfg.user;
      home.homeDirectory = config.users.users.${cfg.user}.home;
      home.stateVersion = lib.mkDefault "26.11";
    };
  };
}
