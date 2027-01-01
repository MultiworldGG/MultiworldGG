"""
Randomized stage palettes
RGB555 colors.

Each is just a preset that changes the hue, saturation, brightness value, and RGB tint of each palette color.
The RGB tint only changes in proportion to how gray the overall color is, so that already bright objects will take partial colors and all that jazz.

TODO: Could probably make a few more unique to each stage. Especially using tints.
"""

import colorsys

class Preset:
    def __init__(self, hue=0.0, sat=1.0, val=1.0, tint=None, mix=0.0):
        self.hue, self.sat, self.val, self.tint, self.mix = hue, sat, val, tint, mix

    def rgb5(self, r, g, b):
        h, s, v = colorsys.rgb_to_hsv(r / 31, g / 31, b / 31)
        h = (h + self.hue / 360) % 1.0
        v = min(1.0, v * self.val)
        out = list(colorsys.hsv_to_rgb(h, min(1.0, s * self.sat), v))
        if self.tint:
            k = self.mix * (1 - s)
            out = [c * (1 - k) + t / 255 * k for c, t in zip(out, self.tint)]
        return tuple(max(0, min(31, round(c * 31))) for c in out)

PRESETS = {
    "dusk":   Preset(hue=-10, sat=1.15, val=0.85, tint=(0x60, 0x30, 0x90), mix=0.45),
    "hue60":  Preset(hue=60, sat=1.6, val=0.95),
    "hue120": Preset(hue=120, sat=1.6, val=0.95),
    "hue180": Preset(hue=180, sat=1.6, val=0.95),
    "hue240": Preset(hue=240, sat=1.6, val=0.95),
    "hue300": Preset(hue=300, sat=1.6, val=0.95),
}


def recolor(palette: bytes, preset: Preset) -> bytes:
    out = bytearray(len(palette))
    for i in range(0, len(palette), 2):
        v = palette[i] | (palette[i + 1] << 8)
        r, g, b = preset.rgb5(v & 31, (v >> 5) & 31, (v >> 10) & 31)
        w = r | (g << 5) | (b << 10)
        out[i], out[i + 1] = w & 0xFF, w >> 8
    return bytes(out)
