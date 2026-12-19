{ pkgs, lib, osConfig, ... }:
{
  home.packages = with pkgs; [
    quickshell kitty swaybg hyprlock hypridle
    thunar pavucontrol networkmanager networkmanagerapplet
    brightnessctl wireplumber playerctl grim slurp wl-clipboard
    libnotify fastfetch jq inter eza bat ripgrep fd git nerd-fonts.jetbrains-mono
    papirus-icon-theme adw-gtk3 bibata-cursors noto-fonts
  ];
  imports = [ ./shell.nix ];
  fonts.fontconfig.enable = true;
  gtk = {
    enable = true;
    font = { name = "Inter"; size = 11; };
    theme = { name = "adw-gtk3-dark"; package = pkgs.adw-gtk3; };
    iconTheme = { name = "Papirus-Dark"; package = pkgs.papirus-icon-theme; };
  };
  home.pointerCursor = {
    enable = true;
    gtk.enable = true;
    name = "Bibata-Modern-Ice";
    package = pkgs.bibata-cursors;
    size = 24;
  };
  dconf.settings."org/gnome/desktop/interface".color-scheme = "prefer-dark";
  xdg.configFile = {
    "hypr/hyprland.lua".text = (builtins.replaceStrings [ ''hl.monitor({ output = "", mode = "preferred", position = "auto", scale = "auto" })'' ] [ "" ] (builtins.readFile ./config/hyprland.lua)) + ''
      hl.monitor({ output = "", mode = ${builtins.toJSON osConfig.nixonomicon.display.mode}, position = "auto", scale = ${builtins.toJSON osConfig.nixonomicon.display.scale} })
    '' + lib.optionalString osConfig.nixonomicon.display.frameworkPanel ''
      hl.monitor({ output = "eDP-1", mode = "2880x1920@60", position = "auto", scale = 1.5 })
    '' + lib.optionalString (osConfig.nixonomicon.spotify.enable && osConfig.nixonomicon.spotify.blur) ''
      -- Malleus: use existing Hyprland blur, no global opacity changes.
      -- Spotify's opaque client requires compositor opacity for desktop blur.
      hl.window_rule({
        name = "nixonomicon-malleus",
        match = { class = "^([Ss]potify|com[.]spotify[.]Client)$" },
        opacity = "0.96 0.94 1.0",
      })
    '' + lib.optionalString osConfig.nixonomicon.vmGuest ''
      hl.on("hyprland.start", function() hl.exec_cmd("spice-vdagent") end)
    '';
    "hypr/hyprlock.conf".source = ./config/hyprlock.conf;
    "hypr/hypridle.conf".source = ./config/hypridle.conf;
    "quickshell".source = ./config/quickshell;
    "quickshell".recursive = true;
    "kitty/kitty.conf".source = ./config/kitty.conf;
    "nixonomicon/fallback.png".source = ./assets/wallpaper.png;
    "nixonomicon/lock.png".source = ./assets/lock-dark.png;
    "nixonomicon/prompt.png".source = ./locker/prompt.png;
  };
}
