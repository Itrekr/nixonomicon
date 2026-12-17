import json, os, pathlib, subprocess, sys, tempfile, time, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'wallpaper'))
import update_activity as u

class Updates(unittest.TestCase):
    def test_commands(self):
        for command in ['sudo nixos-rebuild switch --flake .#host', 'nix flake update', 'nix --extra-experimental-features "nix-command flakes" flake lock', 'nix profile upgrade --all', 'nix-channel --update', 'home-manager switch', 'nix-switch', 'nix-update', 'nix build .#test', 'cd /etc/nixos && sudo nixos-rebuild switch', 'sudo -u testuser nix flake update', 'python3 /nix/store/foo/bin/.nixos-rebuild-wrapped switch']:
            self.assertTrue(u.shell_mutates(command),command)
        for command in ['nix --version', 'nix flake show', 'nix profile list', 'nix eval --expr "flake update"', 'echo "nix flake update"', 'nixos-rebuild list-generations', 'vim nix-switch', 'bash -c "echo nix-switch"']:
            self.assertFalse(u.shell_mutates(command),command)
    def test_proc(self):
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td); d=p/'42';d.mkdir(); (d/'cmdline').write_bytes(b'/nix/store/foo/bin/nix\0flake\0update\0')
            self.assertTrue(u.process_active(p)); (d/'cmdline').write_bytes(b'nix\0flake\0show\0');self.assertFalse(u.process_active(p))
    def test_short_commands_and_pid_reuse(self):
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td); pid=os.getpid(); u.marker(pid,'begin','nix flake update',p)
            self.assertTrue(u.marker_active(p)); u.marker(pid,'end',directory=p)
            self.assertTrue(u.marker_active(p)); old=(p/f'{pid}.json').read_text();u.marker(pid,'end',directory=p);self.assertEqual(old,(p/f'{pid}.json').read_text())
            self.assertFalse(u.marker_active(p,now=time.monotonic()+4))
            (p/f'{pid}.json').write_text(json.dumps({'pid':pid,'start':'impossible','until':None}));self.assertFalse(u.marker_active(p))
    def test_hold(self):
        a=u.Activity();self.assertFalse(a.sample(False,100));self.assertTrue(a.sample(True,101));self.assertTrue(a.sample(False,103));self.assertFalse(a.sample(False,104))
    def test_live_marker_does_not_depend_on_command_progress(self):
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td);u.marker(os.getpid(),'begin','nix-switch',p);self.assertTrue(u.marker_active(p,now=time.monotonic()+3600))
    def test_wiring(self):
        self.assertIn('watch_updates, args=(publish_update,)',(ROOT/'wallpaper/telemetry.py').read_text())
        self.assertIn('s.updateActive?1:0',(ROOT/'wallpaper/index.html').read_text())
        self.assertIn('kb_options = "caps:escape"',(ROOT/'config/hyprland.lua').read_text())
        self.assertIn('add-zsh-hook preexec _nixonomicon_update_begin',(ROOT/'shell.nix').read_text())

class Startup(unittest.TestCase):
    def test_real_startup_fragment(self):
        source=(ROOT/'modules/smoke.nix').read_text()
        fragment=source[source.index('        on) rm -f'):source.index('      if [ "$action" = start ] && [ -n "$session" ]; then\n        for')]
        for mode, pending, disabled, failed, expected in [('start',None,False,None,'apply'),('start','',False,None,'apply'),('start','old',False,'old','apply'),('start','current',False,None,'native (interrupted activation in this session)'),('start',None,True,None,'native (explicitly disabled)'),('start',None,False,'current',''),('on','current',True,'current','apply'),('reload',None,False,'current','')]:
            with self.subTest(mode=mode,pending=pending,disabled=disabled,failed=failed), tempfile.TemporaryDirectory() as td:
                p=pathlib.Path(td)
                if pending is not None:(p/'smoke-load-pending').write_text(pending)
                if disabled:(p/'smoke-disabled').touch()
                if failed:(p/'effects-failed-session').write_text(failed)
                script='set -eu\ndir=$1; action=$2; session=current\nloaded() { return 0; }; disable_live() { :; }\ncase "$action" in\n'+fragment+'\necho apply\n'
                result=subprocess.run(['bash','-c',script,'test',td,mode],capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stderr)
                actual=(p/'effects-status').read_text().strip() if (p/'effects-status').exists() else result.stdout.strip()
                self.assertEqual(actual,expected)
if __name__=='__main__':unittest.main(verbosity=2)
