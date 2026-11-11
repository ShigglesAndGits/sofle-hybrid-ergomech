#!/usr/bin/env python3
"""Generate docs/keyboard-guide.html from the real keymap.

The owner's guide is built from config/sofle_ergomech.keymap so it cannot
drift from the firmware: every legend and every "how do I reach X" answer is
computed from the bindings. Curated content in the template (the "where did
it go" list and the practice drills) is checked against the keymap and the
script fails if it references an output the keymap cannot produce.

    python3 scripts/guide.py            # writes docs/keyboard-guide.html

Note: the guide describes the keymap in this repo. Changes made later in ZMK
Studio live on the keyboard only and are not reflected here.
"""
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
KEYMAP = ROOT / "config/sofle_ergomech.keymap"
TEMPLATE = ROOT / "docs/keyboard-guide.template.html"
OUTPUT = ROOT / "docs/keyboard-guide.html"

# Physical facts about this particular build (not derivable from the keymap).
# Positions index the 58-key layout: rows of 12, then 5 left + 5 right thumbs.
CLICKY = [12, 24, 36, 23, 47, 48, 49, 50, 52, 53, 54, 55, 56, 57]
HOMING_EXTRA = [25, 34, 1, 3, 5, 6, 8, 10]   # A ; 1 3 5 6 8 0
HOMING_USUAL = [28, 31]                      # F J

# binding -> legend, plain-language name, KeyboardEvent.key it produces,
# [shifted legend, shifted name], extra search words
K = {}


def key(code, legend, name, ev=None, shift=None, words=""):
    K[f"kp {code}"] = {"legend": legend, "name": name, "key": ev, "shift": shift, "words": words}


for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    key(c, c, c, c.lower())
for d, s, sn in zip("1234567890", "!@#$%^&*()", [
        "exclamation mark", "at sign", "hash / pound sign", "dollar sign", "percent",
        "caret", "ampersand", "asterisk", "open parenthesis", "close parenthesis"]):
    key(f"N{d}", d, d, d, [s, sn])
key("MINUS", "-", "minus / hyphen", "-", ["_", "underscore"], "dash")
key("EQUAL", "=", "equals", "=", ["+", "plus"])
key("SEMI", ";", "semicolon", ";", [":", "colon"])
key("SQT", "'", "apostrophe", "'", ['"', "quotation mark"], "quote")
key("COMMA", ",", "comma", ",", ["<", "less than"])
key("DOT", ".", "period", ".", [">", "greater than"], "dot decimal point full stop")
key("FSLH", "/", "slash", "/", ["?", "question mark"], "divide forward")
key("GRAVE", "`", "backtick", "`", ["~", "tilde"], "grave")
key("LBKT", "[", "open square bracket", "[", ["{", "open curly brace"])
key("RBKT", "]", "close square bracket", "]", ["}", "close curly brace"])
key("BSLH", "\\", "backslash", "\\", ["|", "pipe / vertical bar"])
key("KP_PLUS", "+", "plus", "+", None, "add")
key("KP_MULTIPLY", "*", "asterisk (multiply)", "*", None, "times star")
key("ESC", "Esc", "Escape", "Escape")
key("TAB", "Tab", "Tab", "Tab")
key("BACKSPACE", "⌫", "Backspace", "Backspace", None, "erase")
key("ENTER", "Enter", "Enter", "Enter", None, "return")
key("SPACE", "Space", "Space", " ", None, "spacebar")
key("DEL", "Del", "Delete", "Delete", None, "forward delete")
key("INS", "Ins", "Insert", "Insert")
key("HOME", "Home", "Home", "Home")
key("END", "End", "End", "End")
key("PG_UP", "PgUp", "Page Up", "PageUp")
key("PG_DN", "PgDn", "Page Down", "PageDown")
key("UP", "↑", "Up arrow", "ArrowUp")
key("DOWN", "↓", "Down arrow", "ArrowDown")
key("LEFT", "←", "Left arrow", "ArrowLeft")
key("RIGHT", "→", "Right arrow", "ArrowRight")
for n in range(1, 13):
    key(f"F{n}", f"F{n}", f"F{n}", f"F{n}", None, "function key")
key("CAPSLOCK", "Caps", "Caps Lock", "CapsLock")
key("PSCRN", "PrtSc", "Print Screen", "PrintScreen", None, "screenshot snip")
key("K_CMENU", "Menu", "Menu key (right-click menu)", "ContextMenu", None, "context application")
key("LCTRL", "Ctrl", "Ctrl", "Control", None, "control")
key("LSHIFT", "Shift", "Shift", "Shift")
key("RSHIFT", "Shift", "Shift", "Shift")
key("LALT", "Alt", "Alt", "Alt")
key("LGUI", "Win", "Windows key", "Meta", None, "super start gui")
key("C_PREV", "⏮", "Previous track", "MediaTrackPrevious", None, "media music")
key("C_PP", "⏯", "Play / pause", "MediaPlayPause", None, "media music")
key("C_NEXT", "⏭", "Next track", "MediaTrackNext", None, "media music")
key("C_MUTE", "Mute", "Mute sound", "AudioVolumeMute", None, "volume silence")

OTHER = {
    "mo NUM": ("Num", "Num: hold for the number pad and mouse buttons"),
    "mo FN": ("Fn", "Fn: hold for arrows, F-keys and the keys that moved"),
    "tog NUMLOCK": ("Num Lock", "Num Lock: keeps the number pad on until you press it again"),
    "mkp LCLK": ("Click", "Left click"),
    "mkp RCLK": ("R-click", "Right click"),
    "mkp MCLK": ("M-click", "Middle click"),
    "mkp MB4": ("Back", "Mouse back button (browser back)"),
    "mkp MB5": ("Fwd", "Mouse forward button (browser forward)"),
    "out OUT_USB": ("USB", "Send typing through the USB cable"),
    "out OUT_BLE": ("BT", "Send typing over Bluetooth"),
    "bt BT_CLR": ("Forget", "Forget the Bluetooth pairing for the selected computer"),
}
for n in range(5):
    OTHER[f"bt BT_SEL {n}"] = (f"PC {n + 1}", f"Switch to Bluetooth computer {n + 1}")
OTHER_WORDS = {
    "mkp LCLK": "mouse left button", "mkp RCLK": "mouse right button context",
    "mkp MCLK": "mouse middle button wheel", "mkp MB4": "mouse", "mkp MB5": "mouse",
    "tog NUMLOCK": "number pad numpad lock", "mo NUM": "number pad numpad layer",
    "mo FN": "function layer", "out OUT_USB": "cable output", "out OUT_BLE": "bluetooth wireless output",
    "bt BT_CLR": "bluetooth unpair clear",
}
for n in range(5):
    OTHER_WORDS[f"bt BT_SEL {n}"] = "bluetooth computer profile switch pair"

LAYER_NODES = {"base": "base_layer", "numlock": "numlock_layer", "num": "num_layer",
               "fn": "fn_layer", "setup": "setup_layer"}


def parse_layers(text):
    text = re.sub(r"//[^\n]*", "", text)
    layers = {}
    for name, node in LAYER_NODES.items():
        m = re.search(node + r"\s*\{.*?\bbindings\s*=\s*<(.*?)>;", text, re.S)
        if not m:
            sys.exit(f"layer node {node} not found in keymap")
        binds = [" ".join(b.split()) for b in m.group(1).split("&") if b.strip()]
        if len(binds) != 58:
            sys.exit(f"{node}: expected 58 bindings, found {len(binds)}")
        layers[name] = binds
    return layers


def main():
    layers = parse_layers(KEYMAP.read_text())
    tokens = {}
    for name, binds in layers.items():
        for b in binds:
            if b in ("trans", "none") or b in tokens:
                continue
            if b in K:
                tokens[b] = dict(K[b], kind="key")
            elif b in OTHER:
                tokens[b] = {"legend": OTHER[b][0], "name": OTHER[b][1], "key": None, "shift": None,
                             "words": OTHER_WORDS.get(b, ""), "kind": "special"}
            else:
                sys.exit(f"{name}: no guide label for binding '&{b}' - add it to scripts/guide.py")

    # The numpad is duplicated on purpose (held + locked); refuse to drift.
    for row_start in (0, 12, 24, 36):
        a = layers["num"][row_start + 6:row_start + 12]
        b = layers["numlock"][row_start + 6:row_start + 12]
        if a != b:
            sys.exit(f"num_layer and numlock_layer right halves differ in row {row_start // 12}")

    info = json.loads((ROOT / "config/info.json").read_text())["layouts"]["LAYOUT"]["layout"]
    geo = [{"x": k["x"], "y": k["y"], "h": k.get("h", 1)} for k in info]
    assert len(geo) == 58

    template = TEMPLATE.read_text()

    # Everything the template's curated lists point at must exist in the keymap.
    producible = set()
    for t in tokens.values():
        if t["key"]:
            producible.add(t["key"])
        if t["shift"]:
            producible.add(t["shift"][0])
    wanted_keys = set(re.findall(r'data-find-key="([^"]+)"', template))
    wanted_keys |= set(re.findall(r"\bk:\s*'((?:[^'\\]|\\.)+)'", template))
    wanted_keys = {w.replace("\\\\", "\\").replace("\\'", "'") for w in wanted_keys}
    wanted_keys = {w.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
                   for w in wanted_keys}
    missing = sorted(wanted_keys - producible)
    wanted_tokens = set(re.findall(r'data-find-token="([^"]+)"', template))
    missing += sorted(wanted_tokens - set(tokens))
    if missing:
        sys.exit(f"template references outputs the keymap cannot produce: {missing}")

    data = {"layers": layers, "tokens": tokens, "geo": geo, "clicky": CLICKY,
            "homingExtra": HOMING_EXTRA, "homingUsual": HOMING_USUAL}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if "/*__DATA__*/" not in template:
        sys.exit("template is missing the /*__DATA__*/ marker")
    page = template.replace("/*__DATA__*/", blob)
    standalone = page
    for marker in ("<!--__HEAD__-->\n", "/*__THEME_START__*/\n", "/*__THEME_END__*/\n", "/*__EXTRA_CSS__*/",
                   "<!--__HERO_START__-->\n", "<!--__HERO_END__-->\n", "/*__EXTRA_JS__*/\n"):
        standalone = standalone.replace(marker, "")
    OUTPUT.write_text(standalone)
    print(f"wrote {OUTPUT.relative_to(ROOT)} ({len(tokens)} distinct bindings)")

    if len(sys.argv) == 3 and sys.argv[1] == "--site":
        site = Path(sys.argv[2])
        site.parent.mkdir(parents=True, exist_ok=True)
        site.write_text(site_variant(page))
        print(f"wrote {site}")


# ---- bironfamily.net variant ------------------------------------------------
# Same page, but wearing the family site's stylesheet (/style.css) instead of
# its own palette, so the site's light/dark toggle and palettes apply.
#     python3 scripts/guide.py --site ~/docker/homelab/landing/public/jordyns-keymap/index.html

SITE_HEAD = """<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/style.css">
<script>document.documentElement.dataset.theme = localStorage.getItem("theme") || (matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark"); try { var p = localStorage.getItem("palette"); if (p) document.documentElement.dataset.palette = p; } catch (e) {} try { if (localStorage.getItem("overdrive") === "on") document.documentElement.dataset.overdrive = "on"; } catch (e) {}</script>
"""

SITE_THEME = """html {
  --mat: var(--bg); --mat-deep: var(--line); --soft: var(--muted);
  --cap: var(--card); --cap-edge: var(--line); --panel: var(--card);
  --click: var(--muted); --click-cap: color-mix(in srgb, var(--ink) 10%, var(--card)); --quiet: var(--accent);
  --num: var(--accent-ink); --num-cap: color-mix(in srgb, var(--accent) 22%, var(--card));
  --fn: var(--accent2-ink); --fn-cap: color-mix(in srgb, var(--accent2) 22%, var(--card));
  --go: var(--up); --hold: var(--ink); --hold-ink: var(--bg); --link: var(--accent-ink);
  --round: var(--serif);
}
"""

SITE_EXTRA_CSS = """
/* family-site dress: mono legends, bordered cards, and the two round parts stay round */
.key, kbd, .fixture, .pad span { font-family: var(--mono); }
.fixture[style*="50%"] { border-radius: 50% !important; }
.says, .tool { border: 1px solid var(--line); }
.tool { border-top: 2px solid var(--accent); }
.tool h2 { font-size: .85rem; margin: 0 0 12px; }
.stage { margin-top: 8px; }
.views button, .btn { font: .85rem var(--mono); }
.btn { border-width: 1px; }
.btn.on, .btn.primary { background: var(--accent); color: var(--bg); border-color: var(--accent); }
.note { border-left-color: var(--accent); }
header.hero { padding-bottom: 0; }
header.hero .hero-contact { margin: 14px 0 20px; }
"""

SITE_HERO = """<header class="hero">
  <div class="theme-row"><button id="theme-toggle" type="button" aria-label="Toggle color theme">[ light ]</button></div>
  <h1>Jordyn's keymap</h1>
  <p>Letters, numbers and punctuation are where your fingers already expect them. Everything else your full-size keyboard has is one thumb-hold away, and this page shows you where.</p>
  <p class="hero-contact"><a href="/">&larr; Back home</a></p>
</header>
"""

SITE_JS = """(() => {
  const btn = document.getElementById('theme-toggle'), root = document.documentElement;
  const label = () => { btn.textContent = root.dataset.theme === 'dark' ? '[ light ]' : '[ dark ]'; };
  label();
  btn.addEventListener('click', () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch (e) {}
    label();
  });
})();
"""


def between(page, start, end, new):
    a, b = page.index(start), page.index(end) + len(end)
    return page[:a] + new + page[b:]


def site_variant(page):
    page = page.replace("<title>Your new keyboard</title>", "<title>Biron Family — Jordyn's Keymap</title>")
    page = page.replace("<!--__HEAD__-->\n", SITE_HEAD)
    page = between(page, "/*__THEME_START__*/\n", "/*__THEME_END__*/\n", SITE_THEME)
    page = page.replace("/*__EXTRA_CSS__*/", SITE_EXTRA_CSS)
    page = between(page, "<!--__HERO_START__-->\n", "<!--__HERO_END__-->\n", SITE_HERO)
    return page.replace("/*__EXTRA_JS__*/\n", SITE_JS)


if __name__ == "__main__":
    main()
