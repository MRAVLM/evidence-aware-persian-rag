#!/usr/bin/env python3
"""Build a transparent PNG of the author's signature from the supplied image.

The path points below were digitised from the signature picture the author sent
(white strokes on a black square).  The output has dark ink strokes on a
transparent background so it can sit on the white form.
"""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "signature.png"
S = 1600          # output size (px)
SS = 3            # supersampling factor
INK = (12, 22, 40, 255)

# Each stroke: (points, width) with points in 0..1 coordinates (y down).
STROKES = [
    # long near-vertical stroke
    ([(0.384, 0.238), (0.381, 0.300), (0.376, 0.390), (0.370, 0.480),
      (0.364, 0.580), (0.358, 0.680), (0.351, 0.770), (0.346, 0.830),
      (0.344, 0.864)], 0.0090),
    # long diagonal from bottom-left to the top-right apex
    ([(0.146, 0.813), (0.225, 0.738), (0.310, 0.656), (0.395, 0.573),
      (0.480, 0.493), (0.560, 0.419), (0.640, 0.344), (0.711, 0.279)], 0.0080),
    # upper curve from the apex to the left hairpin
    ([(0.709, 0.281), (0.670, 0.330), (0.610, 0.382), (0.540, 0.430),
      (0.465, 0.472), (0.395, 0.508), (0.330, 0.545), (0.265, 0.590),
      (0.208, 0.635), (0.174, 0.668), (0.165, 0.684), (0.172, 0.692),
      (0.190, 0.690)], 0.0072),
    # bottom of the loop, left hairpin to the right corner
    ([(0.190, 0.690), (0.300, 0.681), (0.420, 0.668), (0.540, 0.650),
      (0.640, 0.630), (0.684, 0.620), (0.697, 0.622), (0.696, 0.634),
      (0.686, 0.650)], 0.0072),
    # big sweep from the right corner down to the foot of the vertical
    ([(0.686, 0.650), (0.655, 0.690), (0.600, 0.732), (0.530, 0.768),
      (0.455, 0.802), (0.395, 0.830), (0.360, 0.850), (0.346, 0.866)], 0.0078),
    # small handwritten mark under the loop ("امضا")
    ([(0.455, 0.850), (0.447, 0.868), (0.452, 0.886), (0.470, 0.892),
      (0.490, 0.885)], 0.0042),
    ([(0.497, 0.862), (0.495, 0.882), (0.505, 0.900), (0.525, 0.905),
      (0.545, 0.898)], 0.0042),
    ([(0.575, 0.860), (0.582, 0.880), (0.595, 0.900), (0.615, 0.905)], 0.0044),
]


def catmull_rom(points, n=28):
    """Sample a Catmull-Rom spline through the control points."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(points[-1])
    return out


def main():
    big = S * SS
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for pts, w in STROKES:
        curve = catmull_rom(pts)
        px = [(x * big, y * big) for x, y in curve]
        width = max(2, round(w * big))
        d.line(px, fill=INK, width=width, joint="curve")
        r = width / 2
        for x, y in (px[0], px[-1]):
            d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
    # the dot under the small mark
    r = 0.0070 * big
    cx, cy = 0.512 * big, 0.926 * big
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=INK)
    # small mark above the small word
    r = 0.0045 * big
    cx, cy = 0.470 * big, 0.840 * big
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=INK)
    img = img.resize((S, S), Image.LANCZOS)
    # crop to the ink with a small transparent margin
    box = img.split()[3].getbbox()
    pad = 24
    box = (max(0, box[0] - pad), max(0, box[1] - pad),
           min(S, box[2] + pad), min(S, box[3] + pad))
    img = img.crop(box)
    img.save(OUT)
    # a black-background preview for visual comparison
    bg = Image.new("RGB", img.size, (0, 0, 0))
    bg.paste(img, mask=img.split()[3])
    bg.save("/tmp/signature_preview.png")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
