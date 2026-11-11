# Layer Reference

Authoritative source: `config/sofle_ergomech.keymap` (each layer has an ASCII
diagram comment kept in sync with its bindings). Owner's guide, generated from
the keymap: [docs/keyboard-guide.html](docs/keyboard-guide.html). Diagram:
[keymap.svg](keymap.svg).

The keymap targets a touch typist coming from a TKL and a stock Corne. Design
rules (also at the top of the keymap file):

1. BASE has no timing-based behaviors: no hold-taps, tap dances, combos or
   sticky keys.
2. Whatever a TKL has that this board lacks is one thumb-hold away, placed
   where a TKL user would look.
3. Left-hand letters stay transparent on FN, so `Ctrl+C/X/V/Z/A/S` still work
   while the FN thumb is held after selecting with arrows.
4. Clicky switches (Tab, Ctrl, Shifts, Backspace, all thumbs except Space)
   never type a character.

58 positions. The left encoder click and the right five-way switch are left
out of the matrix transform (worn out / broken); see the comment in
`boards/shields/sofle_ergomech/sofle_ergomech.dtsi` to restore them.

## 0 - Base

```
Esc   1 2 3 4 5        6 7 8 9 0  -
Tab   Q W E R T        Y U I O P  Bksp
Ctrl  A S D F G        H J K L ;  '
Shift Z X C V B        N M , . /  Shift
   Ctrl Win Alt Space [Num]   [Fn] Enter Del Caps PrtSc
```

Left thumbs read like a TKL bottom row; Ctrl is also left of A (stock Corne
position). Space left / Enter right matches the Corne. Encoder: smooth scroll.

## 1 - NumLock (toggle: Num + Caps Lock)

Right-hand numpad only, so the left hand keeps typing while it is locked.
Number row untouched. Uses number-row keycodes, not keypad codes, so the
host's Num Lock state cannot turn digits into navigation keys.

```
/ 7 8 9 -
* 4 5 6 + =
0 1 2 3 .
```

## 2 - Num (hold left inner thumb)

The same numpad, plus mouse buttons under the left hand: `F` left click, `D`
right click, `S` middle, `W`/`R` back/forward. The Caps Lock thumb key toggles
NumLock. The numpad is duplicated across layers 1 and 2 on purpose (a held
layer cannot lock itself, and the lockable layer must not carry mouse
buttons); `scripts/guide.py` fails if the two drift apart.

## 3 - Fn (hold right inner thumb)

- Number row: `F1`-`F10` on the matching digits, `F11` on `-`, `F12` on
  Backspace. `` ` `` on Esc.
- Right hand: arrows as an inverted T on `I J K L`, `Home`/`End` on `U`/`O`,
  `PgUp`/`PgDn` on `Y`/`H`, `Ins` on `;`, Menu on `M`, `[ ] \` on `, . /`.
- Trackpad scrolls instead of moving the pointer while held.

Encoder: volume.

## 4 - Setup (hold Num + Fn, conditional tri-layer)

`BT_SEL 0-4` on `1`-`5`, `OUT_USB` on `U`, `OUT_BLE` on `B`, `BT_CLR` on
Backspace, media prev/play/next on `J K L`, mute on `M`. Everything else is
`&none`.

## 5, 6 - reserved

Empty layers that ZMK Studio can turn into real ones.
