# Shared by the locker and its mode command. No UI or authentication here.
# Only an explicit preference overrides the configured default.
nixonomicon_lock_backend() {
  local dir="$1" default_backend="$2" preference
  if [[ -f "$dir/lock-backend" ]]; then
    preference=$(cat -- "$dir/lock-backend" 2>/dev/null || true)
    case "$preference" in
      animated|fallback) printf '%s\n' "$preference"; return ;;
    esac
  fi
  printf '%s\n' "$default_backend"
}

nixonomicon_set_lock_backend() {
  local dir="$1" backend="$2" temporary
  case "$backend" in animated|fallback) ;; *) return 2 ;; esac
  mkdir -p -- "$dir" || return
  temporary=$(mktemp "$dir/.lock-backend.XXXXXXXX") || return
  if ! printf '%s\n' "$backend" > "$temporary" || ! mv -fT -- "$temporary" "$dir/lock-backend"; then
    rm -f -- "$temporary"
    return 1
  fi
}
