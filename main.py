#!/usr/bin/env python3
"""Draw the front page for 29 November 2026 as a 1024x1024 PNG.

Pure Python standard library only: no Pillow, no third-party packages, no
font files on disk. The text is drawn from glyph bitmaps baked into this
file (rendered once from DejaVu at 16 pt and stored as packed bits), and
the PNG is encoded by hand (filter 0 rows, zlib). That is what lets it run
in a minimal pinned image with no network: `python3 -P -s main.py` only
needs the stdlib. Output goes to $MAKEFUN_OUTPUT_DIR (default /output).

Layout: newspaper front page — masthead, one lead story, a band of the
day's numbers, then six more stories in a grid.
"""
import base64
import binascii
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (24, 24, 24)
RED = (163, 18, 27)
GREY = (96, 90, 82)
BAND = (28, 32, 40)
BAND_TEXT = (238, 234, 224)
LINE = (180, 172, 156)

# Glyph bitmaps at 16 pt, one entry per character:
# [advance_px, width_px, height_px, top_px, base64 packed bits]
# top_px is measured from the top of the 64 px render box; the baseline in
# that box sits at 2 * ascent, so top relative to the baseline is
# top_px - 2 * ascent. Bits are row-major, MSB first, 1 = ink.
FONT_DATA = {"serif_b": {"ascent": 16, "descent": 4, "glyphs": {" ": [6, 0, 0, 0, ""], "$": [11, 9, 14, 20, "CAQPjW6Xwfh+D+Xyz8CAQA=="], ",": [6, 4, 5, 29, "M3ZA"], ".": [6, 4, 3, 29, "bmA="], "0": [11, 11, 12, 20, "HwdxxzjnHOOcc45xzjjuD4A="], "1": [11, 9, 12, 20, "HD4XA4HA4HA4HA4HD/A="], "2": [11, 9, 12, 20, "fmeh4PB4OBwYGDB///A="], "3": [11, 10, 12, 20, "fjHMeB4HB4BwDgOg7Hn4"], "4": [11, 11, 12, 20, "B4DwPg/BeG8J4jx/4PAeB+A="], "6": [11, 10, 12, 20, "H5xmG4D/Pe47juO45zj4"], "A": [12, 14, 12, 20, "AwAOAHgB8A3AJwCeBjgf8MPCBxw/"], "B": [14, 13, 12, 20, "f+HHjhxw444f4OPHDzh5w848/8A="], "C": [13, 12, 12, 20, "D8PHODcDcAcAcAcAcDODPGD8"], "D": [14, 14, 12, 20, "f8Djw4cOHjg44OODjg44eOHDjx/w"], "E": [12, 12, 12, 20, "f+OCOAOAOIP4OIOAOAOAOCf+"], "F": [11, 12, 12, 20, "f+OCOAOAOIP4OIOAOAOAOAfg"], "H": [15, 15, 12, 20, "fv5wcODhwcODh/8ODhwcODhwcODj9/A="], "I": [7, 7, 12, 20, "fnDhw4cOHDhw4/A="], "L": [11, 11, 12, 20, "fgcA4BwDgHAOAcA4BwTgv/A="], "M": [18, 17, 12, 20, "fA+eD4+Hxcfi8vE5eJ08R54jzxDHiAPPA/A="], "N": [15, 14, 12, 20, "eDzwY+GPhi8YnmI9iH4h+IPiB54O"], "O": [14, 14, 12, 20, "D8Dzw4ccDnA5wOcDnA5wOOHDzwPw"], "P": [12, 12, 12, 20, "f8OeOPOPOPOeP8OAOAOAOAfg"], "R": [13, 14, 12, 20, "f8Djg48OPDjw44P4DnA44OODhx+e"], "S": [12, 10, 12, 20, "PxhuC4D+H+P4D4Hwfjn8"], "T": [12, 12, 12, 20, "//jxjxDwDwDwDwDwDwDwDwH4"], "U": [14, 14, 12, 20, "/nzgQ4EOBDgQ4EOBDgQ4EPBBwgPw"], "V": [12, 14, 12, 20, "fDzwYcEHDB4gOID2AdAHwB4AOADg"], "W": [18, 20, 12, 20, "fDHjh4Q8eMHHiBz8genYDp0A+fAPnwDw8AcOAHDg"], "X": [12, 13, 12, 20, "/PPCDyA7AfAHgBwB8BvAjgh59/A="], "Y": [11, 13, 12, 20, "fnnhBxg8gOwHwB4A4AcAOAHAH4A="], "a": [10, 10, 9, 23, "PhnAOA4/nOc5zn/A"], "b": [11, 11, 12, 20, "8A4BwD/HnPOce49x7znnf8A="], "c": [10, 9, 9, 23, "HxzcLgcDgcJzHwA="], "d": [11, 11, 12, 20, "A8A4Bx/nPOOcc45xzjnPH/A="], "e": [10, 10, 9, 23, "HhznOc5/3AcJ5h8A"], "f": [7, 8, 12, 20, "Hzs4/jg4ODg4ODj8"], "g": [11, 11, 12, 23, "P+55xzjnHOOcc54/zDmOH4A="], "h": [12, 12, 12, 20, "+AOAOAP4OcOcOcOcOcOcOc/+"], "i": [6, 6, 12, 20, "MMA+OOOOOOO/"], "k": [11, 12, 12, 20, "+AOAOAOeOYOwPgPwO4O8Oc/+"], "l": [6, 6, 12, 20, "+OOOOOOOOOO/"], "m": [17, 17, 9, 23, "/5wc9w5zhznDnGHOMOcYc4z/74A="], "n": [12, 12, 9, 23, "/4OcOcOcOcOcOcOc/+A="], "o": [11, 11, 9, 23, "HwZxxzjnHOOccZwfAA=="], "p": [11, 11, 12, 23, "/4855zj3HuPec85/jgHAfgA="], "r": [8, 9, 9, 23, "/5zOBwOBwOBw/AA="], "s": [9, 9, 9, 23, "PzmYTwfw+RzOfgA="], "t": [7, 8, 12, 20, "cHBw/nBwcHBwcDo+"], "u": [12, 12, 9, 23, "88ccccccccccMcO8H+A="], "v": [9, 11, 9, 23, "fecY4hxB2DoDwHAOAA=="], "w": [14, 16, 9, 23, "fM45xDnsOegf6B54HnAOcAxw"], "y": [9, 11, 12, 23, "fecY4g5B0D4DwHAGAICQHAA="]}}, "serif": {"ascent": 15, "descent": 4, "glyphs": {" ": [5, 0, 0, 0, ""], "'": [4, 2, 4, 18, "/w=="], ",": [5, 4, 4, 28, "MmQ="], ".": [5, 3, 2, 28, "/A=="], "E": [12, 11, 12, 18, "f8YIwRgDCH8MIYAwBgzBv/A="], "G": [13, 12, 12, 18, "D8GGMCYAYAYAYPYDYDMDGHD8"], "H": [14, 14, 12, 18, "fPjAwwMMDDAw/8MDDAwwMMDDAx8+"], "I": [6, 6, 12, 18, "fMMMMMMMMMMf"], "S": [11, 9, 12, 18, "PjGwWA4D4HwHAeDwx8A="], "T": [11, 11, 12, 18, "//GOMYYAwBgDAGAMAYAwD4A="], "a": [10, 10, 9, 21, "PBiAMAw/GMYxjD+A"], "b": [10, 10, 12, 18, "4AgCALwxjGIIgyCMYxu8"], "c": [9, 9, 9, 21, "HhmYTAYDAYRmHgA="], "d": [10, 10, 12, 18, "A4BgGPYzmGYZhmGYYzj3"], "e": [9, 9, 9, 21, "HhmYTDf7AYRmHgA="], "f": [6, 7, 12, 18, "HmTH4gQIECBAh8A="], "g": [10, 10, 12, 21, "PczmGYZhmGYYzj0AQjD4"], "h": [10, 10, 12, 18, "4AgCAPwzDGMYhiGIYhnv"], "i": [5, 5, 13, 17, "IQAOEIQhCE+A"], "k": [10, 10, 12, 18, "4AgCAJ4jCQLA8DYIwjPv"], "l": [5, 5, 12, 18, "4QhCEIQhCfA="], "m": [15, 15, 9, 21, "/nBnMMYhjGIYxDGIYxDGe94="], "n": [10, 10, 9, 21, "/wzDGMYhiGIYhnvA"], "o": [10, 9, 9, 21, "HhmYbDYbDYZmHgA="], "p": [10, 10, 12, 21, "7wxjGIIgyCMYxi8IAgPg"], "r": [8, 8, 9, 21, "/zMwMCAgICB4"], "s": [8, 8, 9, 21, "PGZCYDwGQmY8"], "t": [6, 7, 12, 18, "IECH4gQIECBAkeA="], "u": [10, 10, 9, 21, "4whCEIQhCEIQzB3A"], "v": [9, 10, 9, 21, "ecwjGGQZAoDgOAQA"], "w": [14, 14, 9, 21, "8z2MYjkN5DWw0oHOBjgYQA=="], "y": [9, 10, 12, 21, "ecwjGGQZAoDgEAQDBoHg"], "z": [8, 8, 9, 21, "f0YGDBgQMWF/"]}}, "sans_b": {"ascent": 15, "descent": 4, "glyphs": {" ": [6, 0, 0, 0, ""], "$": [11, 10, 14, 18, "CAID4fzpOgfg/guy7/n8CAIA"], ",": [6, 5, 5, 27, "OdzmAA=="], ".": [6, 4, 3, 27, "d3A="], "0": [11, 11, 12, 18, "Hwfx7zjnHOOcc45xz3j+D4A="], "1": [11, 10, 12, 18, "PB8FwHAcBwHAcBwHB/n+"], "2": [11, 9, 12, 18, "fn+x4PB4ODg4ODg///A="], "3": [11, 9, 12, 18, "Pn+R4OPh+B4HA8P/z8A="], "4": [11, 11, 12, 18, "B4HwPg/DuGcc4xx/7/wOAcA="], "5": [11, 9, 12, 18, "fz+YDAfj+R4HA+P/z8A="], "6": [11, 10, 12, 18, "Hw/nG4D/P+87juOc5/D4"], "8": [11, 10, 12, 18, "Pz/uO45/H887juO85/j4"], "9": [11, 11, 12, 18, "HwfxzzjnHOef8P4BxHD+HwA="], "A": [12, 13, 12, 18, "DwB8B+A/Adwc4OcHHH/j/5wdwOA="], "B": [12, 11, 12, 18, "/x/zz3nvOf8/547x3jv/f8A="], "C": [12, 11, 12, 18, "D8P88bwHAOAcA4B4B4x/h+A="], "D": [13, 12, 12, 18, "/w/88+8O8O8P8P8O8O8+/8/w"], "E": [11, 9, 12, 18, "///8Hg8H+/3g8Hg///A="], "F": [11, 9, 12, 18, "///8Hg8H+/3g8Hg8HgA="], "G": [13, 12, 12, 18, "D+H/PDeAcAcAcfcfeHPHH/D+"], "H": [13, 11, 12, 18, "8P4fw/h/D////4fw/h/D+HA="], "I": [6, 4, 12, 18, "////////"], "K": [12, 12, 12, 18, "8e8894/w/g/A/g/w94888e8P"], "L": [10, 9, 12, 18, "8Hg8Hg8Hg8Hg8Hg///A="], "M": [16, 14, 12, 18, "+H/h/4f/P/z/v375+efnn4x+AfgH"], "N": [13, 11, 12, 18, "8P8f4/5/z935vz/j/H+H8PA="], "O": [14, 13, 12, 18, "D8H/Djzw5we4HcDuD3hxx4/4H4A="], "P": [12, 11, 12, 18, "/x/zz3jvHee/5/jwHgPAeAA="], "R": [12, 11, 12, 18, "/x/zz3nvOf4/x7zz3jvHePA="], "S": [12, 10, 12, 18, "Px/uG4DwH8P4PgOw7/n8"], "T": [11, 11, 12, 18, "///8OAcA4BwDgHAOAcA4BwA="], "U": [13, 11, 12, 18, "8f4/x/j/H+P8f4/x7jn/D4A="], "V": [12, 13, 12, 18, "4HODnDzhw44c4OcDuB+A/APgHgA="], "W": [18, 18, 12, 18, "8cOceOceOc+ce+cO3cOzcPz8Pz4Hj4Hj4Hh4"], "Y": [12, 13, 12, 18, "eHnHjzg7wPwHwB4A4AcAOAHADgA="], "a": [11, 10, 9, 21, "fx/gPP9/3Hc9/z/A"], "b": [11, 10, 12, 18, "4DgOA/z/vO4fh+H87/v8"], "e": [11, 11, 9, 21, "Hwfxxz/n/OAeMf4fgA=="], "f": [7, 8, 12, 18, "Hj44/v44ODg4ODg4"], "k": [11, 10, 12, 18, "4DgOA47nO4/D8P47znuP"], "m": [17, 15, 9, 21, "73n/+893HO45/HP45/HP454="], "n": [11, 10, 9, 21, "7z/vO47juO47juOA"], "u": [11, 10, 9, 21, "47juO47juO95/n+A"], "\u00b7": [6, 4, 3, 23, "d3A="], "\u2014": [16, 16, 2, 24, "f/5//g=="]}}, "sans": {"ascent": 15, "descent": 4, "glyphs": {" ": [5, 0, 0, 0, ""], "%": [15, 15, 12, 18, "ODDYQRECJgbIBzAATgE2BkQIiDGwQcA="], "'": [4, 2, 4, 18, "/w=="], ",": [5, 3, 4, 28, "b2A="], "-": [6, 5, 1, 25, "eA=="], ".": [5, 3, 2, 28, "SA=="], "0": [10, 9, 12, 18, "PDMQ2Gw2Gw2GwyGZh4A="], "1": [10, 8, 12, 18, "OFgYGBgYGBgYGBh/"], "2": [10, 8, 12, 18, "fMaCAwIGDBg4cGD/"], "6": [10, 9, 12, 18, "HjEQGA/nOw2GwyGZx4A="], "9": [10, 9, 12, 18, "PDMw2Gw2GZx+AwERj4A="], ":": [5, 3, 8, 22, "bAAb"], ";": [5, 3, 10, 22, "bAAb2A=="], "A": [11, 11, 12, 18, "DgHAOA2BsGMMYYx/zBkBYDA="], "B": [11, 9, 12, 18, "/mGwWCw38w2DweDw38A="], "C": [11, 11, 12, 18, "D4cYwDAGAMAYAwBgBgDjB8A="], "E": [10, 9, 12, 18, "/2AwGAwH+wGAwGAwH+A="], "F": [9, 8, 12, 18, "/sDAwMD+wMDAwMDA"], "I": [5, 3, 12, 18, "222222A="], "K": [10, 10, 12, 18, "wbDMYzD4PA+DcM4xzDMG"], "N": [12, 10, 12, 18, "4Pw/D2PY8zzPG8bw/D8H"], "O": [13, 12, 12, 18, "D4OMMGYGYDYDYDYDYGMGOMD4"], "P": [10, 9, 12, 18, "/mOw2Gw2O/mAwGAwGAA="], "R": [11, 10, 12, 18, "/jHMMwzDMc/jGMMwbBsD"], "S": [10, 9, 12, 18, "PjGwWAwDwHgGA0Gwz8A="], "U": [12, 10, 12, 18, "wLAsCwLAsCwLAsCQZjj4"], "V": [11, 11, 12, 18, "wGgJgzBjGGMMYNgbAcA4BwA="], "a": [10, 9, 9, 21, "PgGAR+YTCYzOPQA="], "b": [10, 9, 12, 18, "wGAwG852GwWCwWG428A="], "c": [9, 8, 9, 21, "HjFgYGBgYDEe"], "d": [10, 9, 12, 18, "AYDAY7M7DYbDYbDM47A="], "e": [10, 9, 9, 21, "HhmYbDf7AYBjHwA="], "f": [6, 6, 12, 18, "HMI/IIIIIIII"], "g": [10, 9, 12, 21, "HZnYbDYbDYZnHYDIw8A="], "h": [10, 8, 12, 18, "wMDA3ubDw8PDw8PD"], "i": [4, 2, 12, 18, "8///"], "k": [9, 9, 12, 18, "wGAwGGzGw8Hg2GYxmGA="], "l": [4, 2, 12, 18, "////"], "m": [16, 14, 9, 21, "3HOabDGwwsMLDCwwsMLDCA=="], "n": [10, 8, 9, 21, "3ubDw8PDw8PD"], "o": [10, 9, 9, 21, "HhmYbDYbDYZmHgA="], "p": [10, 9, 12, 21, "3nOw2CwWCw3G3mAwGAA="], "r": [7, 6, 9, 21, "34wwwwwwwA=="], "s": [8, 8, 9, 21, "PGJAYDwGA0Y8"], "t": [6, 6, 11, 19, "YY/YYYYYYIPA"], "u": [10, 8, 9, 21, "w8PDw8PDw2c7"], "v": [9, 9, 9, 21, "QbDYxGMhsFg4HAA="], "w": [13, 13, 9, 21, "RxM5mczKYtoe8OOHHBjA"], "x": [9, 9, 9, 21, "YZmNg4DA8NjGYYA="], "y": [9, 9, 12, 21, "QbDYxGMgsHg4DAQGDgA="], "\u00b7": [5, 3, 2, 23, "SA=="], "\u2014": [16, 16, 1, 25, "f/4="], "\u2026": [16, 14, 2, 28, "YxmMYA=="]}}}


def _decode_bits(b64, w, h):
    """Unpack base64 row-major bits into a list of per-row int masks."""
    raw = base64.b64decode(b64)
    rows = []
    bit = 0
    total = w * h
    for _ in range(h):
        mask = 0
        for _ in range(w):
            byte = raw[bit >> 3]
            on = (byte >> (7 - (bit & 7))) & 1
            mask = (mask << 1) | on
            bit += 1
        rows.append(mask)
    return rows


class Canvas:
    """An RGB pixel buffer with tiny drawing primitives."""

    def __init__(self):
        self.px = bytearray(bytes(PAPER) * (W * H))

    def _off(self, x, y):
        return (y * W + x) * 3

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            o = self._off(x, y)
            self.px[o:o + 3] = bytes(color)

    def fill_rect(self, x0, y0, x1, y1, color):
        """Inclusive rectangle, clipped."""
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(W - 1, x1)
        y1 = min(H - 1, y1)
        if x1 < x0 or y1 < y0:
            return
        row = bytes(color) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            o = self._off(x0, y)
            self.px[o:o + len(row)] = row

    def rect(self, x0, y0, x1, y1, color, width=1):
        for i in range(width):
            self.fill_rect(x0 + i, y0 + i, x1 - i, y0 + i, color)
            self.fill_rect(x0 + i, y1 - i, x1 - i, y1 - i, color)
            self.fill_rect(x0 + i, y0 + i, x0 + i, y1 - i, color)
            self.fill_rect(x1 - i, y0 + i, x1 - i, y1 - i, color)

    def rule(self, x, y, w, color=INK, thickness=2):
        self.fill_rect(x, y, x + w - 1, y + thickness - 1, color)

    def vline(self, x, y0, y1, color):
        self.fill_rect(x, y0, x, y1, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        """Bresenham line, width drawn as a square brush."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        r = width // 2
        while True:
            self.fill_rect(x0 - r, y0 - r, x0 + r, y0 + r, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx, cy, rx, ry, color):
        import math
        for dy in range(-ry, ry + 1):
            dx = int(rx * math.sqrt(max(0.0, 1.0 - (dy / ry) ** 2)))
            self.fill_rect(cx - dx, cy + dy, cx + dx, cy + dy, color)

    def ellipse(self, cx, cy, rx, ry, color, width=3):
        import math
        steps = max(24, int(2 * math.pi * max(rx, ry)) // 2)
        for i in range(steps + 1):
            a = 2 * math.pi * i / steps
            self.fill_rect(int(cx + rx * math.cos(a)) - width // 2,
                           int(cy + ry * math.sin(a)) - width // 2,
                           int(cx + rx * math.cos(a)) + width // 2,
                           int(cy + ry * math.sin(a)) + width // 2, color)

    def arc(self, cx, cy, rx, ry, a0, a1, color, width=3):
        import math
        steps = 24
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            pt = (int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)))
            if prev is not None:
                self.line(prev[0], prev[1], pt[0], pt[1], color, width)
            prev = pt

    # -- text -------------------------------------------------------------
    def text_width(self, fk, text, k):
        glyphs = FONT_DATA[fk]["glyphs"]
        total = 0
        for ch in text:
            g = glyphs.get(ch)
            if g is None:
                raise KeyError("no glyph for %r in %s" % (ch, fk))
            total += g[0]
        return total * k

    def text(self, x, y, fk, s, k, color, anchor="la"):
        """Draw text; y is the top of the ascent (Pillow 'a' anchor)."""
        font = FONT_DATA[fk]
        glyphs = font["glyphs"]
        asc = font["ascent"]
        if anchor == "ma":
            x -= self.text_width(fk, s, k) // 2
        elif anchor == "ra":
            x -= self.text_width(fk, s, k)
        base = y + asc * k  # baseline in output pixels
        for ch in s:
            adv, w, h, top, b64 = glyphs[ch]
            if w and h:
                rows = _decode_bits(b64, w, h)
                gy = base + (top - 2 * asc) * k
                for j, mask in enumerate(rows):
                    for i in range(w):
                        if (mask >> (w - 1 - i)) & 1:
                            self.fill_rect(x + i * k, gy + j * k,
                                           x + i * k + k - 1, gy + j * k + k - 1,
                                           color)
            x += adv * k

    def wrap(self, fk, text, k, max_w):
        words = text.split()
        lines, cur = [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if self.text_width(fk, trial, k) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, fk, text, k, max_w, leading, color=INK):
        for ln in self.wrap(fk, text, k, max_w):
            self.text(x, y, fk, ln, k, color)
            y += leading
        return y


def motif(cv, kind, cx, cy, s, color):
    """A tiny geometric motif for a story card, drawn with shapes only."""
    if kind == "ballot":
        cv.rect(cx - s, cy - s // 2, cx + s, cy + s // 2, color, 3)
        cv.line(cx - s // 2, cy, cx - s // 6, cy + s // 3, color, 3)
        cv.line(cx - s // 6, cy + s // 3, cx + s // 2, cy - s // 3, color, 3)
    elif kind == "bag":
        cv.rect(cx - s // 2, cy - s // 3, cx + s // 2, cy + s // 2, color, 3)
        cv.arc(cx, cy - s // 3, s // 3, s // 2, 180, 360, color, 3)
    elif kind == "drone":
        cv.ellipse(cx - 2 * s // 3, cy, s // 3, s // 3, color, 3)
        cv.ellipse(cx + 2 * s // 3, cy, s // 3, s // 3, color, 3)
        cv.fill_rect(cx - s // 2, cy - s // 4, cx + s // 2, cy + s // 4, color)
    elif kind == "blast":
        import math
        for a in range(8):
            ang = a * math.pi / 4
            cv.line(cx, cy, cx + int(math.cos(ang) * s),
                    cy + int(math.sin(ang) * s), color, 3)
        cv.ellipse_fill(cx, cy, s // 3, s // 3, color)
    elif kind == "coin":
        cv.ellipse(cx, cy, s // 2, s // 2, color, 3)
        cv.text(cx, cy - 8, "sans_b", "$", 1, color, anchor="ma")
    elif kind == "sat":
        cv.fill_rect(cx - s // 3, cy - s // 4, cx + s // 3, cy + s // 4, color)
        cv.line(cx - s, cy, cx + s, cy, color, 3)
        cv.line(cx - s, cy - s // 4, cx - s, cy + s // 4, color, 3)
        cv.line(cx + s, cy - s // 4, cx + s, cy + s // 4, color, 3)


LEAD_HEAD = "NETANYAHU OFFERS RIVAL FIRST TURN AS PRIME MINISTER"
LEAD_DECK = ("In a bid to end Israel's deadlock after an inconclusive election, "
             "the prime minister says he will step aside first so Gadi Eisenkot "
             "can lead a unity government. The two met on Sunday in Herzliya.")

STATS = [
    ("53", "Netanyahu alliance\nseats of 120"),
    ("48", "Eisenkot bloc\nseats"),
    ("$13.1bn", "Black Friday\nonline spend"),
    ("1,246", "drones Russia says\nit downed overnight"),
    ("10", "students killed in\nAfghan school blast"),
]

STORIES = [
    ("SPAIN VOTES", "ballot",
     "Spain votes in snap election with far right in reach of power",
     "Conservatives tipped to finish first and need Vox to govern."),
    ("BLACK FRIDAY", "bag",
     "Black Friday online spend hits record $13.1bn",
     "US online sales rose 11%, Adobe Analytics says, beating forecasts."),
    ("UKRAINE WAR", "drone",
     "Russia says it downed 1,246 Ukrainian drones overnight",
     "One of the highest counts of the war; strikes killed at least 10."),
    ("AFGHANISTAN", "blast",
     "Blast near Afghan school kills 10 students",
     "About 110 people were wounded in the explosion in Kunar province."),
    ("BUSINESS", "coin",
     "Buffett gives $11.4bn of Berkshire stock away",
     "Shares go to four family foundations in this year's donation."),
    ("SPACE", "sat",
     "FCC clears SpaceX to launch up to 1m satellites",
     "Approval is for Starmind, a space-based AI data-centre network."),
]


def build():
    cv = Canvas()
    # frame
    cv.rect(14, 14, W - 15, H - 15, INK, 3)
    cv.rect(22, 22, W - 23, H - 23, LINE, 1)

    # masthead
    y = 40
    cv.text(W // 2, y, "serif_b", "THE WORLD IN ONE DAY", 4, INK, anchor="ma")
    y += 78
    cv.rule(60, y, W - 120, INK, 3)
    y += 14
    cv.text(W // 2, y, "sans_b",
            "S A T U R D A Y   ·   2 9   N O V E M B E R   2 0 2 6",
            1, RED, anchor="ma")
    y += 44
    cv.rule(60, y, W - 120, INK, 3)

    # lead story
    y += 22
    cv.text(60, y, "sans_b", "ISRAEL  —  UNITY TALKS", 1, RED)
    y += 32
    y = cv.para(60, y, "serif_b", LEAD_HEAD, 3, W - 120, 56)
    y += 8
    y = cv.para(60, y, "serif", LEAD_DECK, 1, W - 120, 22, color=(58, 54, 48))

    # stat band
    y += 14
    band_h = 88
    cv.fill_rect(40, y, W - 40, y + band_h, BAND)
    cell = (W - 80) // len(STATS)
    for i, (num, label) in enumerate(STATS):
        cx = 40 + cell * i + cell // 2
        cv.text(cx, y + 10, "sans_b", num, 2, BAND_TEXT, anchor="ma")
        for j, ln in enumerate(label.split("\n")):
            cv.text(cx, y + 48 + j * 17, "sans", ln, 1, (180, 176, 164),
                    anchor="ma")
        if i:
            cv.vline(40 + cell * i, y + 12, y + band_h - 12, (90, 94, 104))
    y += band_h + 16

    # story grid: 2 columns x 3 rows
    col_w = (W - 120) // 2
    row_h = 96
    for idx, (kick, kind, head, deck) in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        x0 = 60 + col * col_w
        y0 = y + row * row_h
        if row:
            cv.rule(60, y0 - 8, W - 120, LINE, 1)
        motif(cv, kind, x0 + 26, y0 + 24, 24, RED)
        cv.text(x0 + 62, y0, "sans_b", kick, 1, RED)
        hy = cv.para(x0 + 62, y0 + 21, "serif_b", head, 1, col_w - 82, 20)
        # deck: one line only, truncated to fit
        dtext = deck
        while cv.text_width("sans", dtext, 1) > col_w - 82 and len(dtext) > 3:
            dtext = dtext[:-4] + "…"
        cv.text(x0 + 62, hy + 2, "sans", dtext, 1, GREY)

    # footer
    fy = H - 62
    cv.rule(60, fy, W - 120, INK, 2)
    cv.text(60, fy + 12, "sans",
            "Reported 29 November 2026  ·  Sources: Reuters, Adobe Analytics, AP, BBC",
            1, GREY)
    cv.text(W - 60, fy + 12, "sans_b", "make.fun", 1, GREY, anchor="ra")
    return cv


def png_bytes(px):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png_bytes(cv.px))


if __name__ == "__main__":
    main()
