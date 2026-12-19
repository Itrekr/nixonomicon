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
      -- Hyprland's blur radius/passes are global, not window rule properties.
      -- Keep the existing renderer and opt into a stronger frosted-glass blur.
      hl.config({ decoration = { blur = {
        enabled = true, size = 18, passes = 5, variant = "kawase",
        ignore_opacity = true, new_optimizations = true,
        xray = false, noise = 0.012, vibrancy = 0.0, brightness = 0.82
      } } })
      hl.window_rule({
        name = "nixonomicon-malleus-glass",
        match = { class = "^([Ss]potify|com[.]spotify[.]Client)$" },
        opacity = "0.90 override 0.90 override 1.0 override",
        no_blur = false,
        xray = false,
      })
    '' + lib.optionalString (osConfig.nixonomicon.spotify.enable && !osConfig.nixonomicon.spotify.blur) ''
      -- Solid iron: no bare transparency when blur is opted out.
      hl.window_rule({
        name = "nixonomicon-malleus-solid",
        match = { class = "^([Ss]potify|com[.]spotify[.]Client)$" },
        opacity = "1.0 override 1.0 override 1.0 override",
        opaque = true,
        no_blur = true,
      })
    '' + lib.optionalString osConfig.nixonomicon.spotify.enable ''
      -- Squared silver window edge, complementary to the in-client engravings.
      hl.window_rule({
        name = "nixonomicon-malleus-frame",
        match = { class = "^([Ss]potify|com[.]spotify[.]Client)$" },
        rounding = 3,
        border_size = 2,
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
