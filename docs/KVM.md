# Full-screen QEMU/KVM guest

Install a minimal **x86_64 NixOS 26.11** guest first, without a desktop environment. The installer detects KVM/QEMU and enables guest support; `--vm` is an explicit override. It never changes the Ubuntu host or allocates virtual resources itself.

## Host settings (virt-manager)

Power the guest off before editing hardware. Retain the guest's existing UEFI, storage, network and TPM settings.

| Setting | Recommended starting point |
| --- | --- |
| RAM | 16 GiB; use 24 GiB on a 64 GiB host if substantial work/builds are done in the guest |
| CPU | 8 vCPUs, one socket, CPU model `host-passthrough`; leave resources for the host |
| Storage | VirtIO, at least 100 GiB; 150 GiB if keeping many Nix generations |
| Video | Virtio, 3D acceleration enabled |
| Display | SPICE, listen type None, OpenGL enabled (local render node) |
| Agent channels | Virtio channel `org.qemu.guest_agent.0` and SPICE agent `com.redhat.spice.0` |

Example relevant fragments for `virsh edit VM_NAME` (replace the existing sections rather than adding duplicates; do not overwrite the entire domain XML):

```xml
<memory unit='MiB'>24576</memory>
<currentMemory unit='MiB'>24576</currentMemory>
<vcpu placement='static'>8</vcpu>
<cpu mode='host-passthrough' check='none' migratable='off'>
  <topology sockets='1' dies='1' cores='8' threads='1'/>
</cpu>
```

```xml
<graphics type='spice'>
  <listen type='none'/>
  <gl enable='yes'/>
</graphics>
<video>
  <model type='virtio' heads='1' primary='yes'>
    <acceleration accel3d='yes'/>
  </model>
</video>
```

The local SPICE OpenGL path requires a compatible QEMU/virglrenderer installation and accessible host DRM render node. If the guest refuses to start, inspect the libvirt error; use the ordinary SPICE display with 3D disabled temporarily rather than changing the whole guest or bypassing host security restrictions.

## Fullscreen

Determine the physical host resolution in Ubuntu's **Settings → Displays** (on X11 `xrandr --current` also lists the active modes). Do not assume the laptop's panel is 1920×1200. In virt-manager enable **View → Scale Display → Auto resize VM with window** and enter fullscreen. In the guest run:

```bash
nixonomicon-display list
```

Check the guest's output name and available modes. If the compositor does not automatically adopt the host mode, choose an advertised resolution. Example, only if `Virtual-1` advertises it:

```bash
nixonomicon-display Virtual-1 1920x1200@60 1
```

Persist that mode in `/etc/nixonomicon/local/host.nix` as `nixonomicon.display.mode = "1920x1200@60";` (inside the existing `nixonomicon` attribute set use `display.mode`), then `nix-switch`. Alternatively pass `--vm --resolution 1920x1200@60` at first installation, replacing the example with the host's actual supported mode. Preferred mode with scale 1 is the default. SPICE guest resizing can depend on the viewer, compositor and agent; the explicit mode helper is a fallback, not a way to invent unsupported modes.

For an independent fullscreen viewer on Ubuntu, use `virt-viewer --connect qemu:///system --full-screen VM_NAME` after installing the distro's `virt-viewer` package. Check rendering inside the guest with `glxinfo -B` and `hyprctl monitors all`. A software renderer is a sign to check the virtual GPU configuration, not to give the guest more CPUs blindly. Nixonomicon defaults to the lighter Conjuration compatibility profile inside KVM.

SPICE guest integration can share clipboard data between host and guest. Follow the employer's VM, clipboard and software policies; use a clean test guest, not a replacement for required host security controls.

References: [libvirt domain XML](https://www.libvirt.org/formatdomain.html), [SPICE manual](https://spice.pages.freedesktop.org/spice-space/spice-user-manual.html), [NixOS Virt-manager wiki](https://wiki.nixos.org/wiki/Virt-manager), [virt-viewer manual](https://man.archlinux.org/man/virt-viewer.1), [Hyprland native Lua config](https://wiki.hypr.land/0.57.0/Configuring/Monitors/).
