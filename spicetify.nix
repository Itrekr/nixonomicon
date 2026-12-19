{ pkgs, lib, osConfig, ... }:
let
  palette = import ./config/argent-palette.nix;
  hex = lib.removePrefix "#";
in {
  programs.spicetify = lib.mkIf osConfig.nixonomicon.spotify.enable {
    enable = true;
    # Restrict the unfree exception to this explicitly selected music client.
    # This avoids overriding the host's nixpkgs.config.allowUnfreePredicate.
    spotifyPackage = (import pkgs.path {
      system = pkgs.stdenv.hostPlatform.system;
      config.allowUnfreePredicate = pkg: lib.getName pkg == "spotify";
    }).spotify;
    theme = {
      name = "Malleus";
      src = ./config/spicetify;
      injectCss = true;
      injectThemeJs = true;
      replaceColors = true;
      homeConfig = false;
      extraPkgs = [ pkgs.dejavu_fonts pkgs.nerd-fonts.jetbrains-mono ];
    };
    # spicetify-nix generates [custom] at build time.
    customColorScheme = builtins.mapAttrs (_: hex) {
      text = palette.foreground;
      subtext = palette.muted;
      main = palette.background;
      sidebar = palette.background;
      player = palette.background;
      card = palette.surface;
      shadow = palette.background;
      selected-row = palette.selected;
      button = palette.accent;
      button-active = palette.highlight;
      button-disabled = palette.border;
      tab-active = palette.hover;
      notification = palette.surface;
      notification-error = palette.error;
      misc = palette.panelBorder;
    };
    # Preserve the client's normal launch configuration. Hyprland blur is
    # compositor-side so it also works for an opaque XWayland Spotify client.
    wayland = null;
  };
}
