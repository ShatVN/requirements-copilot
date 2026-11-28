"""Генерация assets/app.ico: документ со строками текста и зелёной галочкой.

Запуск: .\.venv\Scripts\python.exe assets\make_icon.py
"""

from pathlib import Path

from PIL import Image, ImageDraw

S = 256
BLUE = (74, 144, 217, 255)
GREEN = (52, 168, 83, 255)
WHITE = (255, 255, 255, 255)
BORDER = (58, 118, 176, 255)


def rounded(draw, box, radius, fill, outline=None, width=0):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def main():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    x0, y0, x1, y1 = 52, 20, 204, 236
    rounded(d, (x0, y0, x1, y1), 16, WHITE, BORDER, 6)

    fold = 40
    d.polygon(
        [(x1 - fold, y0), (x1, y0 + fold), (x1 - fold, y0 + fold)],
        fill=(226, 236, 246, 255),
        outline=BORDER,
    )
    d.line([(x1 - fold, y0), (x1 - fold, y0 + fold), (x1, y0 + fold)], fill=BORDER, width=6)

    for top in (72, 104, 136):
        rounded(d, (x0 + 20, top, x1 - 20, top + 14), 7, BLUE)

    cx, cy, r = 176, 176, 56
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN, outline=WHITE, width=6)
    d.line([(cx - 24, cy + 2), (cx - 6, cy + 22), (cx + 26, cy - 18)], fill=WHITE, width=14, joint="curve")

    out = Path(__file__).with_name("app.ico")
    img.save(out, sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print(f"OK: {out}")


if __name__ == "__main__":
    main()
