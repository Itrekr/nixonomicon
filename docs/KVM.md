# QEMU/KVM setup

Use a fresh minimal x86_64 NixOS 26.11 guest. The planned Nixonomicon KVM profile enables SPICE and QEMU guest services and selects a lighter animation profile.

Recommended starting point on a 64 GiB host: 24 GiB guest RAM, 8 vCPUs with CPU host-passthrough, VirtIO disk (100–150 GiB), Virtio video with 3D acceleration and a local SPICE display with OpenGL and listen type None. Add the QEMU guest-agent and SPICE channels. Power off the VM before changing hardware; preserve existing firmware, TPM, disk and network settings.

Enable View → Scale Display → Auto resize VM with window in virt-manager, then enter fullscreen. Verify the host's actual panel resolution in its display settings. Guest resizing depends on the viewer and compositor. After the complete source is installed, `nixonomicon-display list` will show modes; `nixonomicon-display Virtual-1 1920x1200@60 1` is an example, not a guaranteed mode or output name. Choose a mode actually advertised by the guest.

References: [libvirt XML](https://www.libvirt.org/formatdomain.html), [SPICE manual](https://spice.pages.freedesktop.org/spice-space/spice-user-manual.html), [NixOS Virt-manager wiki](https://wiki.nixos.org/wiki/Virt-manager).
