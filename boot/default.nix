{ config, lib, pkgs, ... }:
let
  cfg = config.nixonomicon;
  theme = pkgs.runCommand "nixonomicon-plymouth-theme" {} ''
    dir="$out/share/plymouth/themes/nixonomicon"
    mkdir -p "$dir"
    cp ${./theme}/* "$dir/"
    substituteInPlace "$dir/nixonomicon.plymouth" \
      --replace-fail '/share/plymouth/themes/nixonomicon' "$dir"
  '';
in {
  # The pinned NixOS release has only the systemd initrd implementation.
  # Check whether initrd itself is enabled; never change LUKS or bootloader settings.
  options.nixonomicon.bootTheme = lib.mkOption {
    type = lib.types.enum [ "auto" "on" "off" ];
    default = "auto";
    description = "Themed Plymouth boot: auto on an enabled initrd, on requires one, off leaves boot presentation unchanged.";
  };
  config = lib.mkMerge [
    {
      assertions = [{
        assertion = cfg.bootTheme != "on" || config.boot.initrd.enable;
        message = "Nixonomicon's graphical LUKS theme requires an enabled initrd. Keep your existing boot configuration if this assertion fails; do not change encryption setup blindly.";
      }];
    }
    (lib.mkIf (cfg.bootTheme == "on" || ((cfg.enable or false) && cfg.bootTheme == "auto" && config.boot.initrd.enable)) {
      boot.plymouth = {
        enable = lib.mkDefault true;
        theme = lib.mkDefault "nixonomicon";
        themePackages = [ theme ];
      };
    })
  ];
}
