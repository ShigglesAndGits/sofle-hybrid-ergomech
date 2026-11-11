#!/usr/bin/env bash
# Walk a full reflash: RIGHT half (settings reset, then firmware), then LEFT
# half (settings reset, then firmware). Each step waits for a nice!nano UF2
# bootloader drive (double-tap RST), copies one file, and waits for the drive
# to go away. The bootloader cannot tell which half it is, so the ORDER you
# plug/reset the halves in is what matters - follow the prompts.
#
#   scripts/flash-sequence.sh <firmware-dir> [per-step-timeout-seconds]
set -uo pipefail
dir=${1:?usage: flash-sequence.sh <firmware-dir> [timeout]}
timeout=${2:-1800}
SETTLE=8   # seconds settings-reset must run before the next bootloader entry

say() { echo "[$(date +%T)] $*"; notify-send -a "Sofle flash" -t 15000 "Sofle flash" "$*" 2>/dev/null || true; }
drive() { lsblk -rpno NAME,LABEL | awk '$2 ~ /^NICENANO/ {print $1; exit}'; }

steps=(
  "RIGHT|settings-reset.uf2"
  "RIGHT|sofle-right.uf2"
  "LEFT|settings-reset.uf2"
  "LEFT|sofle-left.uf2"
)
for s in "${steps[@]}"; do [[ -f $dir/${s#*|} ]] || { echo "missing $dir/${s#*|}"; exit 1; }; done
[[ -n $(drive) ]] && { say "A NICENANO drive is already mounted. Unplug or reset it and start again, so the first step is certain to be the RIGHT half."; exit 5; }

n=0
for s in "${steps[@]}"; do
  half=${s%|*}; file=${s#*|}; n=$((n + 1))
  say "Step $n/4: double-tap reset on the $half half (USB into this PC) for $file"
  deadline=$((SECONDS + timeout)); done_step=0
  while (( SECONDS < deadline )); do
    dev=$(drive)
    if [[ -n $dev ]]; then
      mnt=$(lsblk -no MOUNTPOINT "$dev" | head -1)
      if [[ -z $mnt ]]; then
        udisksctl mount -b "$dev" >/dev/null 2>&1 || true
        mnt=$(lsblk -no MOUNTPOINT "$dev" | head -1)
      fi
      # Only ever write to a real nRF52840 UF2 bootloader.
      if [[ -n $mnt && -f $mnt/INFO_UF2.TXT ]] && grep -qi 'nrf52840' "$mnt/INFO_UF2.TXT"; then
        echo "  found $dev at $mnt: $(grep -i 'board-id' "$mnt/INFO_UF2.TXT" || true)"
        # The drive can vanish during sync after a good copy; only a failed cp is fatal.
        cp "$dir/$file" "$mnt/" || { say "ERROR: copying $file to the $half half failed. Stopped at step $n."; exit 4; }
        sync || true
        gone=0
        for _ in $(seq 30); do [[ -z $(drive) ]] && { gone=1; break; }; sleep 1; done
        (( gone )) || { say "WARNING: drive still present 30s after copying $file. Stopped at step $n."; exit 2; }
        done_step=1; break
      fi
    fi
    sleep 1
  done
  (( done_step )) || { say "Timed out waiting for the $half half at step $n."; exit 3; }
  if [[ $file == settings-reset.uf2 ]]; then
    say "$half: settings reset flashed. Leave it alone for $SETTLE seconds..."
    sleep "$SETTLE"
  else
    say "$half half is done ($file)."
  fi
done
say "All four flashes done. Power both halves off, then on together, and pair her computers."
