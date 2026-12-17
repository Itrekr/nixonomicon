#!/usr/bin/env bash
# Read-only diagnostic. Run from inside a Hyprland session.
set -u
printf '%s\n' '=== Hyprland version ==='; hyprctl version
printf '\n%s\n' '=== Config errors ==='; hyprctl configerrors
for key in general.layout general.gaps_in general.gaps_out input.follow_mouse dwindle.preserve_split dwindle.use_active_for_splits; do
  printf '\n=== %s ===\n' "$key"; hyprctl getoption "$key"
done
printf '\n%s\n' '=== Active workspace ==='; hyprctl -j activeworkspace | jq '{id, windows, hasfullscreen, layout}'
printf '\n%s\n' '=== Windows (titles omitted) ==='; hyprctl -j clients | jq '[.[] | {class, workspace: .workspace.id, monitor, floating, pseudo, fullscreen, at, size, focusHistoryID}]'
printf '\n%s\n' '=== Monitor geometry ==='; hyprctl -j monitors | jq '[.[] | {id,width,height,scale,reserved,activeWorkspace}]'
