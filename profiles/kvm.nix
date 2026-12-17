{ lib, pkgs, ... }: {
  services.qemuGuest.enable = true;
  services.spice-vdagentd.enable = true;
  hardware.graphics.enable = lib.mkDefault true;
  environment.systemPackages = with pkgs; [ pciutils mesa-demos ];
  nixonomicon.vmGuest = true;
  nixonomicon.display.scale = lib.mkDefault 1;
  nixonomicon.fps = lib.mkDefault 60;
  # Hyprimate auto-selects its lighter compatibility profile in KVM.
  # Preferred mode follows the guest output; the host controls actual resolution.
}
