# Malleus — the sound reliquary

An original Nixonomicon theme inspired by blackened silver engraving, occult astronomical plates and monochrome bitmap ornament. It uses the actual Argent Carbon palette shared with Zen; artwork is original procedural geometry, not a copy of the visual references.

Open [the theme fixture](preview.html) in a browser from the checkout. The fixture loads the shipped CSS and JavaScript against representative classes, but is not Spotify and cannot play audio.

## NixOS

The Nixonomicon module enables Malleus by default. It wraps Spotify with the commit-pinned Spicetify-Nix module during the system build. No mutable Marketplace install or manual `spicetify apply` is needed. The Spotify package is unfree; no global unfree approval is added.

Set the following in your host configuration to opt out:

```nix
nixonomicon.spotify.enable = false;
# Or keep the theme but disable compositor translucency:
nixonomicon.spotify.blur = false;
```

With the default blur enabled, Hyprland uses its existing blur settings and applies 96% active / 94% inactive window opacity only to matching Spotify windows; fullscreen remains 100%. This is whole-window compositor translucency, so artwork and text also become slightly translucent. Check the actual class with `hyprctl clients` if it does not match your client. The theme remains usable without the rule. No whole-desktop blur changes are made.

## Standalone Spicetify

On a non-declarative Spicetify installation, copy `config/spicetify` into `~/.config/spicetify/Themes/Malleus` and use `spicetify config current_theme Malleus color_scheme Argent`, then `spicetify apply`. Do not mix this with Nixonomicon's wrapped Spotify. See [theme documentation](https://spicetify.app/docs/development/themes).

## Validation

- Run `node tests/check_malleus.js` for the Player API mock tests (delayed initialisation, play/pause, song change, re-injection and cleanup). The browser fixture is provided for visual and responsive inspection; the authoring environment could not launch Chromium.
- The CSS embeds an original deterministic PNG engraving; regenerate it with `python3 docs/spicetify/generate-seal.py config/spicetify/user.css` (Pillow required).
- Native Spotify DOM versions, the full Nix build and actual Hyprland rendering still need a smoke test on Nixonomicon. The visual fixture is not a native screenshot. Spotify updates can change CSS selectors; retain native layout/controls and check the theme after dependency upgrades.
- Upstream [Spicetify-Nix module](https://gerg-l.github.io/spicetify-nix/usage.html), [player events](https://spicetify.app/docs/development/api-wrapper/methods/player), [Hyprland Lua rules](https://wiki.hypr.land/0.57.0/configuring/core/rules/window-rules/).
