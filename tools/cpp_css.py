"""Helpers for the token generators: turn CSS colour / shadow strings and lists into C++ constants.

C++ cannot read "rgba(0,0,0,0.45)", so every CSS string gets a numeric twin next to it:
  rgba / #hex        ->  <name>Argb   0xAARRGGBB
  box/text shadow    ->  <name>X, <name>Y, <name>Blur (px) and <name>Argb
Strings and lists are emitted as plain ASCII C++ with octal escapes for UTF-8 bytes (safe on every compiler).
"""
import re

_RGBA = re.compile(r"rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(?:,\s*([\d.]+)\s*)?\)")


def argb(s):
    s = s.strip()
    if s.startswith("#") and len(s) == 7:
        return 0xFF000000 | int(s[1:], 16)
    m = _RGBA.fullmatch(s)
    if not m:
        return None
    r, g, b = (int(round(float(x))) for x in m.groups()[:3])
    a = int(round(float(m.group(4) if m.group(4) is not None else 1) * 255))
    return (a << 24) | (r << 16) | (g << 8) | b


def shadow(s):
    m = re.fullmatch(r"\s*(-?[\d.]+)(?:px)?\s+(-?[\d.]+)(?:px)?\s+([\d.]+)(?:px)?\s+(rgba?\([^)]*\))\s*", s)
    if not m:
        return None
    return float(m.group(1)), float(m.group(2)), float(m.group(3)), argb(m.group(4))


def cstr(s):
    out = []
    for ch in s:
        if ch in '"\\':
            out.append("\\" + ch)
        elif 32 <= ord(ch) < 127:
            out.append(ch)
        else:
            out.extend("\\%03o" % b for b in ch.encode("utf-8"))
    return '"' + "".join(out) + '"'


def twins(name, v):
    """extra C++ lines for a CSS string value (empty if it is neither a colour nor a shadow)"""
    a = argb(v)
    if a is not None:
        return [f"inline constexpr unsigned {name}Argb = 0x{a:08X}u;"]
    sh = shadow(v)
    if sh is not None:
        x, y, blur, a = sh
        return [f"inline constexpr float {name}X = {x}f;", f"inline constexpr float {name}Y = {y}f;",
                f"inline constexpr float {name}Blur = {blur}f;", f"inline constexpr unsigned {name}Argb = 0x{a:08X}u;"]
    return []


def str_list(name, items):
    return [f"inline constexpr const char* {name}[] = {{ " + ", ".join(cstr(i) for i in items) + " };",
            f"inline constexpr int {name}Count = {len(items)};"]
