#!/usr/bin/env python3
"""Draw a realistic, funny phone group-chat screenshot to /output/entry.png.

Falls back to copying the bundled entry.png if Pillow is unavailable.
"""
import os
import shutil
import sys


def _fallback():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    dst = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        dst = os.path.join(os.getcwd(), "entry.png")
    if os.path.exists(src):
        shutil.copyfile(src, dst)
        return dst
    raise SystemExit("Pillow unavailable and no bundled entry.png found")


def _font(size, bold=False):
    from PIL import ImageFont

    candidates = []
    if bold:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    else:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _wrap(draw, text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        box = draw.textbbox((0, 0), trial, font=font)
        if box[2] - box[0] <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


def _draw():
    from PIL import Image, ImageDraw

    W, H = 473, 1024
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    f_time = _font(17, bold=True)
    f_small = _font(12)
    f_small_b = _font(12, bold=True)
    f_name = _font(10, bold=True)
    f_msg = _font(14)
    f_head = _font(15, bold=True)
    f_head_sub = _font(11)
    f_stamp = _font(11)
    f_input = _font(14)

    # ---------- status bar ----------
    d.text((18, 12), "9:41", font=f_time, fill=(20, 20, 20))
    # signal bars
    bx = W - 118
    for i, h in enumerate([5, 8, 11, 14]):
        x = bx + i * 5
        d.rectangle([x, 26 - h, x + 3, 26], fill=(20, 20, 20))
    # wifi arcs
    wx = W - 92
    for r in (10, 7, 4):
        d.arc([wx - r, 20 - r, wx + r, 20 + r], start=210, end=330, fill=(20, 20, 20), width=2)
    d.ellipse([wx - 1, 19, wx + 1, 21], fill=(20, 20, 20))
    # battery 87%
    bat_x, bat_y = W - 58, 14
    d.rounded_rectangle([bat_x, bat_y, bat_x + 36, bat_y + 14], radius=4, outline=(120, 120, 120), width=1)
    d.rectangle([bat_x + 37, bat_y + 4, bat_x + 39, bat_y + 10], fill=(120, 120, 120))
    d.rounded_rectangle([bat_x + 2, bat_y + 2, bat_x + 2 + int(32 * 0.87), bat_y + 12], radius=2, fill=(20, 20, 20))
    d.text((bat_x - 30, 13), "87%", font=f_small, fill=(20, 20, 20))

    # ---------- chat header ----------
    hy = 44
    d.rectangle([0, hy, W, hy + 74], fill=(246, 246, 248))
    d.line([0, hy + 74, W, hy + 74], fill=(210, 210, 214), width=1)
    # back chevron + unread count
    d.line([(20, hy + 24), (11, hy + 34), (20, hy + 44)], fill=(10, 132, 255), width=3)
    d.ellipse([28, hy + 25, 48, hy + 45], fill=(10, 132, 255))
    d.text((34, hy + 28), "3", font=f_small_b, fill=(255, 255, 255))
    # overlapping avatars
    avatars = [("M", (255, 159, 10)), ("D", (48, 176, 199)), ("J", (175, 82, 222))]
    cx = W // 2 - 34
    for i, (initial, color) in enumerate(avatars):
        x = cx + i * 22
        d.ellipse([x, hy + 8, x + 30, hy + 38], fill=color, outline=(246, 246, 248), width=2)
        d.text((x + 10, hy + 14), initial, font=f_small_b, fill=(255, 255, 255))
    title = "Family Group Chat"
    tw = d.textbbox((0, 0), title, font=f_head)[2]
    d.text(((W - tw) // 2, hy + 42), title, font=f_head, fill=(20, 20, 20))
    sub = "5 people"
    sw = d.textbbox((0, 0), sub, font=f_head_sub)[2]
    d.text(((W - sw) // 2, hy + 59), sub, font=f_head_sub, fill=(130, 130, 135))
    # video / info icons on right
    d.rounded_rectangle([W - 62, hy + 24, W - 40, hy + 40], radius=4, outline=(10, 132, 255), width=2)
    d.polygon([(W - 40, hy + 28), (W - 32, hy + 24), (W - 32, hy + 40), (W - 40, hy + 36)], outline=(10, 132, 255))
    d.ellipse([W - 28, hy + 22, W - 8, hy + 42], outline=(10, 132, 255), width=2)
    d.text((W - 22, hy + 25), "i", font=f_small_b, fill=(10, 132, 255))

    # ---------- messages ----------
    y = hy + 82
    stamp = "Today 7:38 PM"
    stw = d.textbbox((0, 0), stamp, font=f_stamp)[2]
    d.text(((W - stw) // 2, y), stamp, font=f_stamp, fill=(150, 150, 155))
    y += 18

    max_bubble_w = 330
    pad_x, pad_y = 11, 5
    line_h = 17

    name_colors = {
        "Mom": (210, 105, 0),
        "Dad": (0, 122, 145),
        "Jake": (140, 60, 190),
        "Mia": (200, 40, 90),
    }

    def bubble(sender, text, mine=False, show_name=True, gap=4):
        nonlocal y
        if not mine and show_name:
            d.text((16, y), sender, font=f_name, fill=name_colors.get(sender, (120, 120, 120)))
            y += 13
        lines = _wrap(d, text, f_msg, max_bubble_w - pad_x * 2)
        widths = [d.textbbox((0, 0), ln, font=f_msg)[2] for ln in lines]
        bw = max(widths) + pad_x * 2
        bh = len(lines) * line_h + pad_y * 2
        if mine:
            x0 = W - 12 - bw
            fill, tcol = (10, 132, 255), (255, 255, 255)
        else:
            x0 = 12
            fill, tcol = (233, 233, 235), (20, 20, 20)
        d.rounded_rectangle([x0, y, x0 + bw, y + bh], radius=16, fill=fill)
        # little tail
        if mine:
            d.polygon([(x0 + bw - 4, y + bh - 12), (x0 + bw + 3, y + bh - 2), (x0 + bw - 14, y + bh - 2)], fill=fill)
        else:
            d.polygon([(x0 + 4, y + bh - 12), (x0 - 3, y + bh - 2), (x0 + 14, y + bh - 2)], fill=fill)
        ty = y + pad_y
        for ln in lines:
            d.text((x0 + pad_x, ty), ln, font=f_msg, fill=tcol)
            ty += line_h
        y += bh + gap
        return y

    def photo_bubble(sender):
        nonlocal y
        d.text((16, y), sender, font=f_name, fill=name_colors.get(sender, (120, 120, 120)))
        y += 13
        x0, pw, ph = 12, 200, 116
        d.rounded_rectangle([x0, y, x0 + pw, y + ph], radius=14, fill=(226, 232, 238))
        # fridge-cam still: fridge, open door, figure with sauce stain
        d.rectangle([x0 + 16, y + 12, x0 + 84, y + 92], fill=(240, 244, 248), outline=(150, 160, 170), width=2)
        d.line([x0 + 16, y + 38, x0 + 84, y + 38], fill=(150, 160, 170), width=2)
        d.rectangle([x0 + 24, y + 46, x0 + 54, y + 58], fill=(255, 200, 90), outline=(180, 140, 60), width=1)
        d.rectangle([x0 + 84, y + 12, x0 + 102, y + 92], fill=(210, 218, 226), outline=(150, 160, 170), width=2)
        # person
        d.ellipse([x0 + 122, y + 20, x0 + 144, y + 42], fill=(245, 205, 160), outline=(120, 100, 80), width=1)
        d.rectangle([x0 + 120, y + 42, x0 + 146, y + 76], fill=(90, 140, 200))
        d.ellipse([x0 + 128, y + 49, x0 + 140, y + 61], fill=(190, 40, 30))  # sauce stain
        d.line([x0 + 120, y + 50, x0 + 100, y + 62], fill=(90, 140, 200), width=5)
        d.line([x0 + 126, y + 76, x0 + 124, y + 92], fill=(70, 70, 80), width=5)
        d.line([x0 + 140, y + 76, x0 + 142, y + 92], fill=(70, 70, 80), width=5)
        d.rectangle([x0, y + ph - 20, x0 + pw, y + ph], fill=(30, 30, 30))
        d.text((x0 + 8, y + ph - 16), "FRIDGE CAM  7:31 PM", font=_font(10, bold=True), fill=(255, 255, 255))
        y += ph + 4

    bubble("Mom", "Who ate the lasagna I labeled DO NOT TOUCH - MOM?")
    bubble("Me", "not it", mine=True)
    bubble("Dad", "Not me. I was asleep.")
    bubble("Jake", "dad. fridge cam. sauce. on your shirt.")
    bubble("Dad", "That stain is from yesterday")
    bubble("Mom", "The lasagna was made TODAY, Gary.")
    bubble("Dad", "...I can explain")
    bubble("Mia", "Please do. I made popcorn for this.")
    bubble("Mom", "Jake. Send the screenshot.")
    photo_bubble("Jake")
    bubble("Dad", "OK it was me. In my defense, DO NOT TOUCH felt like a challenge")
    bubble("Mom", "You are sleeping on the couch tonight")
    bubble("Me", "dad nooo", mine=True)
    # read receipt under my last bubble
    rr = "Read 7:44 PM"
    rrw = d.textbbox((0, 0), rr, font=f_stamp)[2]
    d.text((W - 12 - rrw, y - 2), rr, font=f_stamp, fill=(150, 150, 155))
    y += 14
    bubble("Dad", "The couch is where I ate it. Full circle.")

    # typing indicator
    y += 1
    d.text((16, y), "Mom", font=f_name, fill=name_colors["Mom"])
    y += 13
    d.rounded_rectangle([12, y, 72, y + 26], radius=13, fill=(233, 233, 235))
    for i, shade in enumerate([(170, 170, 175), (150, 150, 155), (130, 130, 135)]):
        cxp = 28 + i * 16
        d.ellipse([cxp - 4, y + 9, cxp + 4, y + 17], fill=shade)
    y += 30
    d.text((16, y), "Mom is typing...", font=f_stamp, fill=(150, 150, 155))

    # ---------- input bar ----------
    iy = H - 78
    d.rectangle([0, iy, W, H], fill=(246, 246, 248))
    d.line([0, iy, W, iy], fill=(210, 210, 214), width=1)
    d.ellipse([12, iy + 12, 40, iy + 40], fill=(233, 233, 235))
    d.text((20, iy + 15), "+", font=_font(18, bold=True), fill=(100, 100, 105))
    d.rounded_rectangle([48, iy + 10, W - 52, iy + 42], radius=16, fill=(255, 255, 255), outline=(210, 210, 214), width=1)
    d.text((62, iy + 18), "iMessage", font=f_input, fill=(170, 170, 175))
    # mic icon
    mx = W - 34
    d.rounded_rectangle([mx - 4, iy + 14, mx + 4, iy + 30], radius=4, fill=(100, 100, 105))
    d.arc([mx - 9, iy + 20, mx + 9, iy + 36], start=0, end=180, fill=(100, 100, 105), width=2)
    d.line([mx, iy + 36, mx, iy + 42], fill=(100, 100, 105), width=2)
    # home indicator
    d.rounded_rectangle([(W - 120) // 2, H - 14, (W + 120) // 2, H - 9], radius=2, fill=(30, 30, 30))

    return img


def main():
    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        _fallback()
        return
    img = _draw()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        img.save(out, "PNG", optimize=True)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
        img.save(out, "PNG", optimize=True)
    print(f"wrote {out} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
