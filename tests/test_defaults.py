"""Fresh-install default policy checks; not a native Wayland/PAM/NixOS test."""
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
POLICY = ROOT / "scripts/lock-policy.sh"

class Defaults(unittest.TestCase):
    def shell(self, body, directory, *args):
        return subprocess.run(
            ["bash", "-eu", "-c", 'source "$1"; shift; ' + body,
             "test", str(POLICY), str(directory), *args],
            check=True, capture_output=True, text=True,
        ).stdout.strip()

    def test_fresh_user_and_persisted_preference(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = pathlib.Path(temp) / "config"
            status = 'nixonomicon_lock_backend "$1" "$2"'
            self.assertEqual(self.shell(status, directory, "animated"), "animated")
            self.assertEqual(self.shell(status, directory, "fallback"), "fallback")
            self.shell('nixonomicon_set_lock_backend "$1" fallback', directory)
            self.assertEqual(self.shell(status, directory, "animated"), "fallback")
            self.shell('nixonomicon_set_lock_backend "$1" animated', directory)
            self.assertEqual(self.shell(status, directory, "fallback"), "animated")
            (directory / "lock-backend").write_text("invalid\n")
            self.assertEqual(self.shell(status, directory, "animated"), "animated")
            (directory / "lock-backend").unlink()
            (directory / "animated-lock").touch()  # legacy enrollment
            self.assertEqual(self.shell(status, directory, "animated"), "animated")

    def test_installer_and_module_defaults(self):
        installer = (ROOT / "install.sh").read_text()
        module = (ROOT / "modules/default.nix").read_text()
        boot = (ROOT / "boot/default.nix").read_text()
        desktop = (ROOT / "default.nix").read_text()
        self.assertIn("smoke=true; lock_backend=animated; boot_theme=auto", installer)
        self.assertIn("--fallback-lock) lock_backend=fallback", installer)
        self.assertIn("--no-boot-theme) boot_theme=off", installer)
        self.assertIn('lockBackend = "%s"; bootTheme = "%s";', installer)
        self.assertIn('default = "animated";', module)
        self.assertIn('default = "auto";', boot)
        self.assertIn('cfg.bootTheme == "auto" && config.boot.initrd.systemd.enable', boot)
        self.assertIn('cfg.bootTheme != "on" || config.boot.initrd.systemd.enable', boot)
        self.assertIn("./modules/smoke.nix ./boot", desktop)
        self.assertIn("autologin=false", installer)
        self.assertIn('autologin = lib.mkEnableOption', desktop)

    def test_lock_security_and_recovery_wiring(self):
        module = (ROOT / "modules/default.nix").read_text()
        qml = (ROOT / "locker/shell.qml").read_text()
        self.assertIn('nixonomicon_set_lock_backend "$dir" fallback', module)
        self.assertIn('nixonomicon_set_lock_backend "$dir" animated', module)
        self.assertIn('if [ "$backend" = animated ] && [ ! -r /etc/pam.d/nixonomicon-lock ]; then', module)
        self.assertIn('quickshell -p ${locker}/shell.qml >> "$log" 2>&1\n        exit $?', module)
        self.assertIn('if (root.authenticated && lock.secure) { lock.locked = false', qml)
        self.assertIn('result === PamResult.Success', qml)
        self.assertIn('lock_cmd = nixonomicon-lock', (ROOT / "config/hypridle.conf").read_text())
        self.assertIn('nixonomicon-lock --manual', (ROOT / "config/hyprland.lua").read_text())
        self.assertIn('nixonomicon-lock', (ROOT / "config/quickshell/shell.qml").read_text())

if __name__ == "__main__":
    unittest.main(verbosity=2)
