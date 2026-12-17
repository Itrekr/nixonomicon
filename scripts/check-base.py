#!/usr/bin/env python3
"""Conservative public-installer preflight; rejects non-standard source imports."""
import re
import sys
from pathlib import Path

def check(base):
    for name in ('configuration.nix', 'hardware-configuration.nix'):
        text = (base / name).read_text()
        # Avoid false positives on normal generated line comments.
        text = '\n'.join(line for line in text.splitlines() if not line.lstrip().startswith('#'))
        if re.search(r'(?im)\b(?:hashedPassword|initialHashedPassword|initialPassword|password|privateKey|accessToken|apiKey|clientSecret)\s*=', text):
            raise ValueError(f'{name}: possible credential; use manual integration.')
        if re.search(r'(?m)\b(?:home-manager\.|programs\.hyprland\.enable\s*=\s*true|services\.xserver\.enable\s*=\s*true|services\.desktopManager\.|services\.displayManager\.|services\.greetd\.|services\.getty\.autologinUser)', text):
            raise ValueError(f'{name}: existing desktop or login manager; use manual integration.')
        if re.search(r'<[^>]+>', text.replace('<nixpkgs/nixos/modules/installer/scan/not-detected.nix>', '')):
            raise ValueError(f'{name}: non-standard channel import; use manual integration.')
        for match in re.findall(r'(?<![\w/])\./[A-Za-z0-9_./-]+', text):
            if match != './hardware-configuration.nix':
                raise ValueError(f'{name}: additional local dependency {match}; use manual integration.')

if __name__ == '__main__':
    try:
        check(Path(sys.argv[1]))
    except (OSError, ValueError) as e:
        sys.exit(str(e))
