#!/usr/bin/env bash
set -euo pipefail
if [[ $# == 0 || ${1:-} == list ]]; then exec hyprctl monitors all; fi
if [[ $# -lt 2 || $# -gt 3 || ! $1 =~ ^[A-Za-z0-9_.-]+$ || ! $2 =~ ^[0-9]{3,5}x[0-9]{3,5}(@[0-9]{2,3}(\.[0-9]+)?)?$ || ! ${3:-1} =~ ^[1-3](\.[0-9]+)?$ ]]; then
  echo 'Usage: nixonomicon-display list | nixonomicon-display OUTPUT WIDTHxHEIGHT[@HZ] [SCALE]' >&2; exit 2
fi
# Inputs restricted to simple names and numeric mode/scale; no Lua injection.
hyprctl eval -- "hl.monitor({ output = \"$1\", mode = \"$2\", position = \"auto\", scale = ${3:-1} })"
