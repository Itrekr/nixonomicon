{ config, lib, pkgs, ... }:
let
  theme = pkgs.runCommand "nixonomicon-plymouth-theme" {} ''
    dir="$out/share/plymouth/themes/nixonomicon"
    mkdir -p "$dir"
    cp ${./theme}/* "$dir/"
    substituteInPlace "$dir/nixonomicon.plymouth" \
      --replace-fail '/share/plymouth/themes/nixonomicon' "$dir"
  '';
in {
  # Only activated by the dedicated boot-theme flake output. No cryptsetup, key,
  # LUKS UUID, initrd implementation or bootloader settings are changed.
  assertions = [{
    assertion = config.boot.initrd.systemd.enable;
    message = "Nixonomicon's graphical LUKS theme requires a systemd initrd. Keep your existing boot configuration if this assertion fails; do not change encryption setup blindly.";
  }];
  boot.plymouth = {
    enable = true;
    theme = lib.mkForce "nixonomicon";
    themePackages = [ theme ];
  };
}
