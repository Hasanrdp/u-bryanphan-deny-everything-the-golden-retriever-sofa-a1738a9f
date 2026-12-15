#!/usr/bin/env python3
"""Deny Everything: a golden retriever, an exploded sofa cushion, zero remorse.

Pure-stdlib editorial cartoon. Shapes are rasterised at 2x and box-downsampled
to 1024x1024, then written as a PNG with zlib. No Pillow, no network, and the
output is byte-for-byte deterministic.
"""
import hashlib
import math
import os
import struct
import zlib

# The finished cartoon, pinned: if a future edit changes a single pixel,
# the program refuses to write a picture nobody has looked at.
EXPECTED_BYTES = 60745
EXPECTED_SHA256 = "6848ed94b3af45a62ded76eb6db8a728f856e3d9c49dbc57fcee4f1c2d94ff2e"

S = 2                      # supersample factor
W = H = 1024 * S
px = bytearray(W * H * 3)

INK = (38, 44, 54)
CREAM = (247, 231, 199)
WALL = (250, 238, 210)
FLOOR = (196, 138, 90)
FLOOR_D = (172, 114, 70)
RUG = (214, 92, 78)
RUG_D = (188, 72, 62)
TEAL = (31, 122, 122)
TEAL_D = (22, 94, 98)
TEAL_L = (52, 150, 148)
CORAL = (232, 106, 82)
CORAL_D = (198, 78, 60)
GOLD = (232, 163, 61)
GOLD_D = (199, 128, 38)
GOLD_L = (246, 195, 110)
MUZZLE = (252, 230, 190)
WHITE = (255, 253, 248)
FLUFF_SH = (214, 222, 228)
PINK = (244, 143, 160)
NOSE = (52, 42, 44)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    if x1 < x0 or not (0 <= y < H):
        return
    i = (y * W + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x, y, w, h, c):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, x * S, (x + w) * S - 1, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = ((yy / S - cy) / ry) ** 2
        if t >= 1:
            continue
        dx = rx * math.sqrt(1 - t)
        span(yy, (cx - dx) * S, (cx + dx) * S, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            span(yy, a * S, b * S, c)


def line(x1, y1, x2, y2, w, c):
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1
    ox, oy = -dy / n * w / 2, dx / n * w / 2
    poly([(x1 + ox, y1 + oy), (x2 + ox, y2 + oy),
          (x2 - ox, y2 - oy), (x1 - ox, y1 - oy)], c)
    ellipse(x1, y1, w / 2, w / 2, c)
    ellipse(x2, y2, w / 2, w / 2, c)


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        ellipse(cx, cy, r, r, c)


def outlined_ellipse(cx, cy, rx, ry, c, w=5):
    ellipse(cx, cy, rx + w, ry + w, INK)
    ellipse(cx, cy, rx, ry, c)


def puff(cx, cy, r):
    """One cloud of cushion stuffing: ink-backed white lobes, soft shadow."""
    lobes = [(-0.62, 0.18, 0.55), (0.0, -0.28, 0.72), (0.62, 0.15, 0.58),
             (-0.25, 0.32, 0.6), (0.35, 0.35, 0.55)]
    for dx, dy, k in lobes:
        ellipse(cx + dx * r, cy + dy * r + 3, r * k + 4, r * k * 0.82 + 4, INK)
    for dx, dy, k in lobes:
        ellipse(cx + dx * r, cy + dy * r + 4, r * k, r * k * 0.82, FLUFF_SH)
    for dx, dy, k in lobes:
        ellipse(cx + dx * r, cy + dy * r - 3, r * k, r * k * 0.82, WHITE)


FONT = {
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    " ": ["00000"] * 7,
}


def text(x, y, s, k, c):
    for ch in s:
        for row, bits in enumerate(FONT[ch]):
            for col, b in enumerate(bits):
                if b == "1":
                    rect(x + col * k, y + row * k, k, k, c)
        x += 6 * k


def scene():
    # Room: warm wall, skirting, wooden floor, rug.
    rect(0, 0, 1024, 1024, WALL)
    for x in range(40, 1024, 96):
        rect(x, 0, 26, 796, CREAM)
    rect(0, 788, 1024, 14, FLOOR_D)
    rect(0, 802, 1024, 222, FLOOR)
    for y in (852, 908, 964):
        rect(0, y, 1024, 5, FLOOR_D)
    ellipse(512, 946, 470, 72, RUG_D)
    ellipse(512, 940, 452, 64, RUG)
    ellipse(512, 940, 380, 48, CORAL)

    # Crooked picture frame: even the wall art felt the blast.
    poly([(86, 108), (252, 84), (272, 238), (104, 264)], INK)
    poly([(100, 120), (240, 100), (256, 226), (116, 248)], WHITE)
    ellipse(178, 158, 34, 34, GOLD)
    poly([(116, 240), (168, 176), (208, 220), (232, 192), (250, 234)], TEAL)

    # Sofa body.
    rrect(96, 352, 832, 430, 54, INK)
    rrect(106, 362, 812, 410, 46, TEAL)
    for x in (140, 392, 644):                       # back cushions
        rrect(x, 386, 240, 238, 34, INK)
        rrect(x + 7, 393, 226, 224, 28, TEAL_L if x == 392 else TEAL)
    rrect(78, 520, 150, 300, 58, INK)               # arms
    rrect(796, 520, 150, 300, 58, INK)
    rrect(88, 530, 130, 280, 50, TEAL_D)
    rrect(806, 530, 130, 280, 50, TEAL_D)
    ellipse(153, 566, 58, 34, TEAL_L)
    ellipse(871, 566, 58, 34, TEAL_L)
    rect(150, 812, 34, 58, INK)                     # feet
    rect(840, 812, 34, 58, INK)

    # The two innocent seat cushions, either side of the crime scene.
    for x in (212, 636):
        rrect(x, 636, 196, 128, 30, INK)
        rrect(x + 7, 643, 182, 114, 24, TEAL_L)
        line(x + 24, 700, x + 172, 700, 5, TEAL_D)

    # The exploded centre cushion: dark torn hole, coral fabric flaps
    # peeled back like a burst seam, stuffing erupting out of it.
    poly([(398, 640), (626, 640), (656, 770), (368, 770)], INK)
    poly([(410, 652), (614, 652), (640, 758), (384, 758)], (74, 52, 58))
    flaps = [
        [(412, 640), (286, 552), (340, 656), (262, 636), (352, 740),
         (300, 724), (398, 792), (416, 706)],
        [(612, 640), (742, 546), (688, 656), (766, 632), (676, 742),
         (730, 722), (630, 794), (610, 706)],
        [(440, 756), (410, 830), (486, 786), (512, 846), (548, 786),
         (614, 832), (588, 756)],
    ]
    for f in flaps:
        poly([(x, y + 6) for x, y in f], INK)
        poly(f, CORAL)
    line(404, 648, 386, 716, 6, CORAL_D)
    line(620, 648, 642, 720, 6, CORAL_D)

    # Stuffing mound the dog has chosen as its throne.
    for cx, cy, r in ((420, 712, 74), (512, 736, 92), (606, 712, 74),
                      (462, 672, 62), (566, 672, 62)):
        puff(cx, cy, r)

    # ---- The golden retriever, planted proudly in the middle of it. ----
    # Tail, a feathery plume curled round with fluff caught on the tip.
    for (x1, y1, x2, y2, w, c) in (
            (630, 750, 724, 724, 78, INK), (630, 750, 724, 724, 62, GOLD),
            (724, 724, 780, 650, 72, INK), (724, 724, 780, 650, 56, GOLD),
            (780, 650, 792, 584, 60, INK), (780, 650, 792, 584, 44, GOLD_L)):
        line(x1, y1, x2, y2, w, c)
    puff(796, 566, 38)

    # Body and cream chest.
    outlined_ellipse(512, 606, 168, 196, GOLD, 6)
    ellipse(512, 640, 104, 150, MUZZLE)
    ellipse(512, 612, 82, 118, (253, 240, 210))

    # Hind paws splayed either side, front legs ramrod straight:
    # the posture of a dog with absolutely nothing to hide.
    outlined_ellipse(372, 788, 72, 36, GOLD, 5)
    outlined_ellipse(652, 788, 72, 36, GOLD, 5)
    for x in (352, 384, 632, 664):
        line(x, 770, x, 796, 6, GOLD_D)
    for x in (448, 576):
        line(x, 636, x, 796, 74, INK)
        line(x, 636, x, 796, 60, GOLD)
        outlined_ellipse(x, 806, 46, 28, GOLD_L, 5)
        for dx in (-18, 0, 18):
            line(x + dx, 792, x + dx, 818, 5, GOLD_D)

    # Ears first, so the head overlaps them.
    outlined_ellipse(374, 402, 62, 122, GOLD_D, 6)
    outlined_ellipse(650, 402, 62, 122, GOLD_D, 6)
    ellipse(382, 420, 38, 92, (176, 108, 30))
    ellipse(642, 420, 38, 92, (176, 108, 30))

    # Head, held high.
    outlined_ellipse(512, 372, 156, 138, GOLD, 6)
    ellipse(512, 318, 118, 76, GOLD_L)
    # Muzzle and nose.
    outlined_ellipse(512, 446, 92, 66, MUZZLE, 5)
    outlined_ellipse(512, 416, 40, 28, NOSE, 4)
    ellipse(498, 406, 13, 8, (130, 118, 120))
    # Smug, closed, entirely innocent mouth, tipped up at one corner.
    line(512, 444, 512, 472, 7, INK)
    line(512, 472, 472, 486, 7, INK)
    line(512, 472, 556, 482, 7, INK)
    line(556, 482, 570, 468, 7, INK)
    ellipse(540, 496, 17, 12, PINK)                 # tiny tongue tip

    # Half-lidded side-eye: pupils slid hard away from the wreckage,
    # lids lowered in serene, unbothered denial, brows raised above.
    for cx in (446, 578):
        outlined_ellipse(cx, 356, 34, 38, WHITE, 5)
        ellipse(cx + 16, 362, 15, 19, NOSE)
        ellipse(cx + 21, 354, 5, 6, WHITE)
        poly([(cx - 36, 318), (cx + 36, 318), (cx + 36, 342),
              (cx, 330), (cx - 36, 342)], GOLD_L)
        line(cx - 34, 340, cx, 329, 7, INK)
        line(cx, 329, cx + 34, 340, 7, INK)
    line(404, 306, 480, 292, 12, GOLD_D)
    line(544, 292, 620, 306, 12, GOLD_D)
    # Rosy cheeks: charm, and not a shred of guilt.
    ellipse(410, 430, 30, 18, (240, 168, 120))
    ellipse(614, 430, 30, 18, (240, 168, 120))

    # Fluff evidence worn as a hat, plus one piece on the nose.
    puff(512, 208, 56)
    puff(436, 236, 34)
    puff(594, 234, 36)
    puff(552, 398, 24)
    # The throne itself, redrawn in front of the dog's base so the dog
    # visibly sits IN the exploded cushion, fluff spilling over its paws.
    for cx, cy, r in ((330, 756, 62), (700, 756, 62), (392, 806, 56),
                      (638, 806, 56), (512, 838, 60)):
        puff(cx, cy, r)

    # Fluff absolutely everywhere: airborne, on the arms, drifting down.
    for cx, cy, r in ((196, 452, 46), (828, 438, 50), (300, 330, 34),
                      (736, 318, 36), (140, 640, 42), (888, 648, 44),
                      (262, 540, 30), (768, 532, 30), (356, 196, 28),
                      (676, 176, 30), (120, 330, 30), (906, 322, 32),
                      (470, 128, 26), (600, 108, 24)):
        puff(cx, cy, r)
    # Small stray wisps.
    for cx, cy in ((250, 250), (790, 240), (180, 760), (852, 768),
                   (330, 440), (700, 452), (512, 96), (96, 500), (930, 512)):
        puff(cx, cy, 17)
    # Drifts on the floor in front of the sofa.
    for cx, cy, r in ((212, 912, 66), (392, 946, 76), (640, 946, 76),
                      (822, 910, 64), (512, 972, 70)):
        puff(cx, cy, r)

    # The denial, delivered deadpan.
    poly([(664, 286), (724, 206), (700, 280)], INK)
    poly([(668, 276), (714, 220), (698, 274)], WHITE)
    rrect(640, 44, 356, 184, 46, INK)
    rrect(648, 52, 340, 168, 40, WHITE)
    text(692, 84, "WASN'T", 8, INK)
    text(756, 156, "ME.", 8, CORAL_D)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            i = ((2 * y) * W + 2 * x) * 3
            j = (y * 1024 + x) * 3
            for k in range(3):
                out[j + k] = (px[i + k] + px[i + 3 + k] +
                              px[i + W * 3 + k] + px[i + W * 3 + 3 + k]) // 4
    return bytes(out)


def png(rgb):
    raw = b"".join(b"\x00" + rgb[y * 3072:(y + 1) * 3072] for y in range(1024))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    scene()
    data = png(downsample())
    assert len(data) == EXPECTED_BYTES, f"{len(data)} bytes, want {EXPECTED_BYTES}"
    digest = hashlib.sha256(data).hexdigest()
    assert digest == EXPECTED_SHA256, f"sha256 {digest}, want {EXPECTED_SHA256}"
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(data)
    print(f"wrote /output/entry.png ({len(data)} bytes)")


if __name__ == "__main__":
    main()
