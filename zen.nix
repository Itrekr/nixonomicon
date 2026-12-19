# Requires zen-browser.homeModules.beta (imported by flake.nix).
{ ... }:
let
  palette = import ./config/argent-palette.nix;
  names = builtins.attrNames palette;
  themeCss = file: builtins.replaceStrings
    (map (name: "@argent-${name}@") names)
    (map (name: palette.${name}) names)
    (builtins.readFile file);
in {
  # The Zen module supplies the desktop ID and URL/HTML MIME defaults.
  xdg.mimeApps.enable = true;
  home.sessionVariables.BROWSER = "zen-beta";

  programs.zen-browser = {
    enable = true;
    setAsDefaultBrowser = true;
    profiles.default = {
      isDefault = true;
      settings = {
        "toolkit.legacyUserProfileCustomizations.stylesheets" = true;
        "browser.theme.content-theme" = 0;
        "browser.theme.toolbar-theme" = 0;
        # Use the native collapsed toolbar, not the auto-hidden compact mode.
        "zen.view.sidebar-expanded" = false;
        "zen.view.use-single-toolbar" = false;
        "zen.view.compact.enable-at-startup" = false;
        "zen.view.compact.animate-sidebar" = true;
        "zen.view.compact.show-sidebar-and-toolbar-on-hover" = true;
        "zen.tabs.vertical.right-side" = false;
      };
      userChrome = themeCss ./config/zen/userChrome.css;
      userContent = themeCss ./config/zen/userContent.css;
    };
  };
}
