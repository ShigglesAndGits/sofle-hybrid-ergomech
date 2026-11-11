# Sofle Hybrid Ergomech ZMK Configuration

Custom ZMK firmware for a [Sofle Hybrid](https://ergomech.store/) split keyboard:
wireless, trackpad-equipped, with a keymap aimed at a TKL typist.

## Hardware

| | Left half | Right half |
|---|---|---|
| Controller | nice!nano v2 | nice!nano v2 |
| Split role | Central (talks to hosts) | Peripheral (talks to left half) |
| Display | nice!view with [nice-view-gem](https://github.com/M165437/nice-view-gem) custom screen | none |
| Pointing | — | Cirque Pinnacle trackpad (I2C; tap-to-click is not enabled) |
| Encoder | EC11 | EC11 |
| Power | 18650 cell | 18650 cell |

Firmware builds run on GitHub Actions (`build.yaml`). ZMK, Zephyr's supported
4.1 fixes branch, and nice-view-gem are pinned to exact revisions in
`config/west.yml`; the build image is pinned by digest. `scripts/build.py`
applies the reviewed split-input patch and verifies the resolved dependencies.
The `firmware` artifact contains `sofle-left/sofle-left.uf2`,
`sofle-right/sofle-right.uf2`, and `settings-reset/settings-reset.uf2`, plus
resolved configs, manifests, checksums, and ELF symbols for diagnostics.

See [FIRMWARE-UPDATE.md](FIRMWARE-UPDATE.md) for the September 2026 fixes,
their limitations, reset/flash sequence, and rollback baseline.

## Layers

The keymap was rebuilt from scratch in November 2026 for a new owner: a touch
typist coming from a TKL and a stock Corne. See [LAYERS.md](LAYERS.md) for the
design rules and every layer, and [keymap.svg](keymap.svg) for a diagram.

| # | Layer | Access | Encoder |
|---|-------|--------|---------|
| 0 | Base | default | smooth scroll |
| 1 | NumLock | toggle with Num + Caps Lock | (falls through) |
| 2 | Num | hold left inner thumb | (falls through) |
| 3 | Fn | hold right inner thumb | volume |
| 4 | Setup | hold Num + Fn together (tri-layer) | volume |
| 5-6 | reserved | for ZMK Studio | |

The encoder click and the five-way switch are not mapped (worn / broken).

## Owner's guide

[docs/keyboard-guide.html](docs/keyboard-guide.html) is a self-contained,
interactive page for the person using the keyboard: clickable layout, "find a
key" by typing or by pressing it on any keyboard, practice drills, and the
ZMK Studio steps. It is generated from the keymap, so regenerate it after any
keymap change:

```sh
python3 scripts/guide.py
```

The script fails if the guide's curated content refers to something the
keymap cannot produce.

A copy themed after the family site is published at
<https://bironfamily.net/jordyns-keymap/>. To refresh it:

```sh
python3 scripts/guide.py --site ~/docker/homelab/landing/public/jordyns-keymap/index.html
rsync -a ~/docker/homelab/landing/public/jordyns-keymap/ root@10.100.10.20:/root/caddy-internal/landing-public/jordyns-keymap/
```

`scripts/flash-sequence.sh <firmware-dir>` walks a full reflash (right half:
settings reset then firmware; then the left half) as bootloader drives appear.

## ZMK Studio

The left half is built with ZMK Studio support (USB only, no unlock step).
Plug the left half in, open <https://zmk.studio> in Chrome or Edge, connect
over USB, edit, save.

- Once Studio has saved anything, the keyboard uses its stored keymap and
  **ignores keymap changes in newly flashed firmware** until "Restore Stock
  Settings" is chosen in Studio (or settings are reset).
- Studio cannot edit the encoder bindings, the Num + Fn tri-layer, or the
  Fn trackpad-scroll override; those stay in the keymap file.
- The physical layout Studio draws is `physical_layout0` in
  `boards/shields/sofle_ergomech/sofle_ergomech.dtsi`.
- Studio replaced the temporary USB keystroke logging on the left half.

## Bluetooth

Five BLE profiles; select with `&bt BT_SEL 0-4` on Setup (Num + Fn + `1`-`5`),
clear the active profile's bond with `&bt BT_CLR` (Num + Fn + Backspace). Windows-compat decisions
(static address instead of RPA, legacy-pairing fallback, 1M PHY) are documented
inline in `config/sofle_ergomech.conf`; split-link tuning notes live in the
per-half `.conf` files under `boards/shields/sofle_ergomech/`.

## Regenerating the keymap diagram

```sh
pipx install keymap-drawer
python3 scripts/guide.py
keymap -c keymap_drawer.config.yaml parse -z config/sofle_ergomech.keymap -o sofle_ergomech.yaml
keymap -c keymap_drawer.config.yaml draw sofle_ergomech.yaml -j config/info.json -o keymap.svg
```

## License

MIT.
