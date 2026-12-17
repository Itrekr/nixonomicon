# Requires zen-browser.homeModules.beta (imported by flake.nix).
{ ... }:
{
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
      userChrome = builtins.readFile ./config/zen/userChrome.css;
      userContent = builtins.readFile ./config/zen/userContent.css;
    };
  };
}
