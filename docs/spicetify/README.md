# Malleus — the sound reliquary

An original Nixonomicon theme inspired by blackened silver engraving, Celtic interlacing, letterpress and monochrome bitmap ornament. It uses the actual Argent Carbon palette shared with Zen; artwork is original procedural geometry, not a copy of the visual references. The sigil is deliberately not an eye.

![Actual bundled typefaces against the subdued knot watermark; contrast swatch, not a Spotify screenshot](watermark-preview.png)

[Transparent knot asset](sigil.png)

![Nine-slice wrought-silver image frame](frame.png)

Malleus uses **UnifrakturMaguntia** blackletter for major headings and **IM FELL English** Roman/Italic across normal interface text (including Encore component descendants, menus and dialogs), while timings and shortcuts remain monospaced. The unmodified, SIL Open Font License font files and notices are in [the font directory](../../config/spicetify/fonts). NixOS installs these fonts with the theme via fontconfig, without runtime downloads. The local fixture references the same bundled fonts.

Sources: [UnifrakturMaguntia](https://github.com/google/fonts/tree/5174b3333331c966c38f4355d50b03ca1c1df2f9/ofl/unifrakturmaguntia) · [IM FELL English](https://github.com/google/fonts/tree/5174b3333331c966c38f4355d50b03ca1c1df2f9/ofl/imfellenglish).

Open [the theme fixture](preview.html) in a browser from the checkout. The fixture loads the shipped CSS and JavaScript against representative classes, but is not Spotify and cannot play audio.

## NixOS

The Nixonomicon module enables Malleus by default. It wraps Spotify with the commit-pinned Spicetify-Nix module during the system build. No mutable Marketplace install or manual `spicetify apply` is needed. The Spotify package is unfree; no global unfree approval is added.

Set the following in your host configuration to opt out:

```nix
nixonomicon.spotify.enable = false;
# Or keep the theme but disable compositor translucency:
nixonomicon.spotify.blur = false;
```

### Strong glass or solid iron

With the default blur enabled, Malleus sets the native Kawase blur to size **18**, **5 passes**, and keeps blur enabled even when the VM automatically selects the Conjuration compatibility profile. The profile keeps its smaller smoke grid. Blur uses `ignore_opacity = true` and reduced brightness. The Spotify class rule explicitly enables blur and sets active/inactive opacity to 90%, with 100% in fullscreen. This is whole-window compositor translucency: text and album art also become slightly translucent. Since blur radius/passes are compositor-wide in Hyprland 0.57, other translucent windows inherit this stronger blur; opaque windows are unchanged. More passes can affect VM/GPU performance.

If the actual window appears translucent but unblurred, or the renderer is too slow, set `nixonomicon.spotify.blur = false;` in the host config and rebuild. This selects a fully opaque Spotify rule and restores the original compositor blur settings, rather than allowing bare transparency. To diagnose the active settings and matching client, run:

```sh
hyprctl getoption decoration:blur:size
hyprctl getoption decoration:blur:passes
hyprctl clients
hyprctl configerrors
```

The ornamentation is independent of blur: outer silver trim, nested pane frames and matching image edges remain visible in solid mode. The Hyprland outer window gets a square, silver border while the engraved trim is rendered inside Spotify. Native blur on the user's actual VM/GPU must still be inspected.

## Standalone Spicetify

On a non-declarative Spicetify installation, install the bundled TTF files into the system or user font directory (for Linux, `~/.local/share/fonts/Malleus/` and refresh fontconfig). Then copy `config/spicetify` into `~/.config/spicetify/Themes/Malleus` and use `spicetify config current_theme Malleus color_scheme Argent`, then `spicetify apply`. Do not mix this with Nixonomicon's wrapped Spotify. See [theme documentation](https://spicetify.app/docs/development/themes).

## Validation

- Run `node tests/check_malleus.js` for the Player API mock tests (delayed initialisation, play/pause, song change, re-injection and cleanup). The browser fixture is provided for visual and responsive inspection; the authoring environment could not launch Chromium.
- Run `python3 tests/check_malleus_assets.py` (Pillow required) to verify the embedded artwork, transparent frame interior, exact original font/license blobs and preview paths.
- The CSS embeds original deterministic PNG knot and frame engravings; regenerate them with `python3 docs/spicetify/generate-seal.py config/spicetify/user.css` (Pillow required).
- The first two theme revisions have been run by the user. The new compatibility-profile fix, UI-wide typography and wallpaper contrast must be confirmed on the native client. The visual fixture is not a native screenshot. Spotify updates can change CSS selectors; retain native layout/controls and check the theme after dependency upgrades.
- Upstream [Spicetify-Nix module](https://gerg-l.github.io/spicetify-nix/usage.html), [player events](https://spicetify.app/docs/development/api-wrapper/methods/player), [Hyprland Lua rules](https://wiki.hypr.land/0.57.0/configuring/core/rules/window-rules/).
