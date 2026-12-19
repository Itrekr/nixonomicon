# Malleus — the sound reliquary

An original Nixonomicon theme inspired by blackened silver engraving, alchemical copperplate illustrations, letterpress and monochrome bitmap ornament. It uses the actual Argent Carbon palette shared with Zen; artwork combines original procedural geometry with a generated natural-history illustration, not a copy of the visual references. The winding serpent with a naturalistic viper head, rounded engraved scales, elemental and planetary glyphs, celestial trajectories and manuscript border forms a single astrological plate. The head is an original generated natural-history engraving, blended into the procedural coils using the bundled [head source](viper-head.png). The transparent plate is rendered directly at 2880 × 912 pixels (three times the original width and height), using a compact indexed silver-ink palette.

![Actual bundled typefaces against the faded alchemical serpent banner; contrast swatch, not a Spotify screenshot](watermark-preview.png)

[Transparent serpent engraving](serpent.png)

![Nine-slice wrought-silver image frame](frame.png)

Malleus uses **UnifrakturMaguntia** blackletter for major headings and **IM FELL English** Roman/Italic across normal interface text (including Encore component descendants, menus and dialogs), while timings and shortcuts remain monospaced. The unmodified, SIL Open Font License font files and notices are in [the font directory](../../config/spicetify/fonts). NixOS installs these fonts with the theme via fontconfig, without runtime downloads. The local fixture references the same bundled fonts.

Sources: [UnifrakturMaguntia](https://github.com/google/fonts/tree/5174b3333331c966c38f4355d50b03ca1c1df2f9/ofl/unifrakturmaguntia) · [IM FELL English](https://github.com/google/fonts/tree/5174b3333331c966c38f4355d50b03ca1c1df2f9/ofl/imfellenglish).

Open [the theme fixture](preview.html) in a browser from the checkout. The fixture loads the shipped CSS against representative classes, but is not Spotify and cannot play audio.

## NixOS

The Nixonomicon module enables Malleus by default. It wraps Spotify with the commit-pinned Spicetify-Nix module during the system build. No mutable Marketplace install or manual `spicetify apply` is needed. The Spotify package is unfree; no global unfree approval is added.

Set `nixonomicon.spotify.enable = false;` in your host configuration to opt out.

### Solid iron

Malleus is fully opaque. Its Spotify-only Hyprland rule disables blur and sets active, inactive and fullscreen opacity to 100%; it does not change native blur settings for the rest of the desktop. The previous `nixonomicon.spotify.blur` option is retained solely for old host configurations and has no effect.

The horizontal serpent engraving spans the full width and height of the chapter header, including compact windows. It fits both axes so the entire snake and its tablets stay visible; its proportions adapt to the banner. A low-opacity silver engraving and a top-to-bottom ink wash keep the plate quieter than the white foreground text without hiding the left half. It is an original engraving, not a crop of the reference. Engraved panels and cover frames remain intact. Playback buttons retain their native layout and keyboard-focus indication without an added decorative halo or background ring.

## Standalone Spicetify

On a non-declarative Spicetify installation, install the bundled TTF files into the system or user font directory (for Linux, `~/.local/share/fonts/Malleus/` and refresh fontconfig). Then copy `config/spicetify` into `~/.config/spicetify/Themes/Malleus` and use `spicetify config current_theme Malleus color_scheme Argent`, then `spicetify apply`. Do not mix this with Nixonomicon's wrapped Spotify. See [theme documentation](https://spicetify.app/docs/development/themes).

## Validation

- Run `python3 tests/check_malleus_assets.py` (Pillow required) to verify the embedded artwork, transparent frame interior, exact original font/license blobs and preview paths.
- The CSS embeds original reproducible PNG serpent plate and frame engravings; regenerate them with `python3 docs/spicetify/generate-seal.py config/spicetify/user.css` (Pillow required).
- The first theme revisions have been run by the user. The revised solid-window and serpent banner must be confirmed on the native client. The visual fixture is not a native screenshot. Spotify updates can change CSS selectors; retain native layout/controls and check the theme after dependency upgrades.
- Upstream [Spicetify-Nix module](https://gerg-l.github.io/spicetify-nix/usage.html), [Hyprland Lua rules](https://wiki.hypr.land/0.57.0/configuring/core/rules/window-rules/).
