# Explicit laptop profile; never applied to a VM or another Framework generation.
{ config, lib, pkgs, ... }: {
  services.fwupd.enable = true;
  services.power-profiles-daemon.enable = lib.mkDefault true;
  services.upower.enable = lib.mkDefault true;
  services.thermald.enable = lib.mkDefault true;
  hardware.bluetooth.enable = lib.mkDefault true;
  zramSwap.enable = lib.mkDefault true;
  hardware.graphics.enable = true;
  hardware.graphics.extraPackages = [ pkgs.intel-media-driver ];
  environment.systemPackages = with pkgs; [ powertop libva-utils vulkan-tools pciutils ];
  # The 2880x1920 panel is 1920x1280 logical at 1.5x. The user can change it.
  nixonomicon.display.frameworkPanel = true;
  nixonomicon.fps = lib.mkDefault 60;
  # Initialise balanced exactly once; retain subsequent user choices.
  systemd.services.nixonomicon-balanced = lib.mkIf config.services.power-profiles-daemon.enable {
    description = "Initial Framework balanced power profile";
    wantedBy = [ "multi-user.target" ];
    after = [ "power-profiles-daemon.service" ];
    requires = [ "power-profiles-daemon.service" ];
    unitConfig.ConditionPathExists = "!/var/lib/nixonomicon/power-profile-initialized";
    serviceConfig = {
      Type = "oneshot";
      StateDirectory = "nixonomicon";
      ExecStart = "${pkgs.power-profiles-daemon}/bin/powerprofilesctl set balanced";
      ExecStartPost = "${pkgs.coreutils}/bin/touch /var/lib/nixonomicon/power-profile-initialized";
    };
  };
  # No automatic brightness limit. The power daemon owns later profile selection.
}
