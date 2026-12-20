# Encrypted boot test

The standard desktop install works without encryption. To test the complete themed startup, install a fresh NixOS 26.11 system with a passphrase-protected LUKS2 root first. Keep the existing working VM disk as a backup. Never run partitioning commands against the host disk.

Use UEFI with Secure Boot disabled for the installation media. Inside a disposable guest with a verified empty virtual disk at /dev/vda, create a 2 GiB FAT32 EFI system partition and a LUKS2 partition covering the remaining space. Put ext4 inside the unlocked mapping named cryptroot, mount it at /mnt and mount the EFI partition at /mnt/boot. The EFI partition stays unencrypted. Do not add an unencrypted swap partition. See [NixOS full disk encryption](https://wiki.nixos.org/wiki/Full_Disk_Encryption).

Run nixos-generate-config --root /mnt. Confirm the generated hardware-configuration.nix contains boot.initrd.luks.devices."cryptroot".device pointing to the LUKS partition's stable device path. If missing, add it with the UUID from cryptsetup luksUUID /dev/vda2. Enable systemd-boot with EFI variable access in configuration.nix. The pinned NixOS release uses systemd initrd exclusively; do not set the removed boot.initrd.systemd.enable option. Use a normal wheel user and set the account password with passwd in the installed system, not in the Nix configuration. Do not add a desktop manager or flake to the minimal configuration.

Boot the installed system and confirm that a passphrase is required before the root filesystem becomes accessible. Run lsblk -o NAME,TYPE,FSTYPE,MOUNTPOINTS to verify the mounted root is backed by a crypt device.

Then install:

```bash
nix --extra-experimental-features 'nix-command flakes' run --no-write-lock-file github:Itrekr/nixonomicon -- install --vm --resolution 1920x1200@60 --boot-theme --autologin
```

Reboot from the graphical VM console. Check the themed passphrase prompt, correct/incorrect passphrase handling, transition to the desktop, lock/unlock with the account password, and logout returning to a password greeter. If the graphical prompt fails, try Escape to reveal the console prompt or select the previous NixOS generation. Do not change LUKS keys to troubleshoot an artwork issue.

The compatible boot theme is automatic (`--no-boot-theme` disables it); autologin is independently optional. `--boot-theme` explicitly requires an enabled initrd. Encryption is configured by the base installation, not by Nixonomicon. The unencrypted EFI partition and lack of verified boot mean this is encrypted root/data, not protection against all boot-chain tampering. Autologin is inappropriate with unattended disk unlock.
