import importlib.util, pathlib, tempfile, subprocess, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('check_base', ROOT/'scripts/check-base.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
class PublicTests(unittest.TestCase):
    def test_clean_config_guard(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)
            (p/'hardware-configuration.nix').write_text('{ modulesPath, ... }: { imports = [ (modulesPath + "/profiles/qemu-guest.nix") ]; }')
            c=p/'configuration.nix'; c.write_text('{ ... }: { imports = [ ./hardware-configuration.nix ]; users.users.alice.isNormalUser = true; system.stateVersion = "26.11"; # ordinary\n}')
            base.check(p)
            for bad in ['imports = [ ./private.nix ];','services.greetd.enable = true;', 'users.users.alice.initialPassword = "example";', 'imports = [ <nixpkgs> ];']:
                c.write_text('{ ... }: { '+bad+' }')
                with self.assertRaises(ValueError):base.check(p)
    def test_install_help_and_bad_mode(self):
        r=subprocess.run(['bash',str(ROOT/'install.sh'),'--help'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0); self.assertIn('--framework-13-pro',r.stdout)
        r=subprocess.run(['bash',str(ROOT/'install.sh'),'install','--resolution','bad'],capture_output=True,text=True)
        self.assertNotEqual(r.returncode,0);self.assertIn('Invalid resolution',r.stderr)
    def test_display_rejects_injection(self):
        r=subprocess.run(['bash',str(ROOT/'scripts/display.sh'),'bad"name','1920x1200'],capture_output=True,text=True)
        self.assertEqual(r.returncode,2)
    def test_package_and_profile_wiring(self):
        h=(ROOT/'home.nix').read_text();f=(ROOT/'flake.nix').read_text();m=(ROOT/'default.nix').read_text()
        for banned in ('firefox','foot','/home/nixonomicon'):
            self.assertNotIn(banned,h)
        self.assertIn('kitty',h);self.assertIn('zen-browser.homeModules.beta',f)
        self.assertIn('framework-intel-core-ultra-series3',f);self.assertIn('services.qemuGuest.enable', (ROOT/'profiles/kvm.nix').read_text())
        self.assertIn('nixonomicon.fps = lib.mkDefault 60', (ROOT/'profiles/framework13-pro.nix').read_text())
        self.assertIn('home-manager.users.${cfg.user}',m)
        self.assertNotIn('nixos-development',f);self.assertNotIn('inputs.base',f)
if __name__=='__main__':unittest.main(verbosity=2)
