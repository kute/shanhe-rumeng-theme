"""Generate a preview sheet showing all 9 packages (main + 4 combos + 4 seasons)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PACKAGES = [
    ("主包", "锁屏 盖聂 · 桌面 卫庄", "assets/wallpaper-v2/lockscreen-geine.jpg", "assets/wallpaper-v2/launcher-weizhuang.jpg"),
    ("剑圣篇", "锁屏 盖聂 · 桌面 端木蓉", "assets/wallpaper-v2/lockscreen-geine.jpg", "assets/characters/duanmurong.jpg"),
    ("流沙篇", "锁屏 卫庄 · 桌面 白凤", "assets/wallpaper-v2/launcher-weizhuang.jpg", "assets/characters/baifeng.jpg"),
    ("阴阳篇", "锁屏 少司命 · 桌面 大司命", "assets/characters/shaosiming.jpg", "assets/characters/dasiming.jpg"),
    ("霜雪篇", "锁屏 雪女 · 桌面 高渐离", "assets/characters/xuenv.jpg", "assets/characters/gaojianli.jpg"),
    ("春", "锁屏 端木蓉 · 桌面 高月", "assets/characters/duanmurong.jpg", "assets/characters/gaoyue.jpg"),
    ("夏", "锁屏 荆天明 · 桌面 盖聂", "assets/characters/tianming.jpg", "assets/wallpaper-v2/lockscreen-geine.jpg"),
    ("秋", "锁屏 少司命 · 桌面 卫庄", "assets/characters/shaosiming.jpg", "assets/wallpaper-v2/launcher-weizhuang.jpg"),
    ("冬", "锁屏 雪女 · 桌面 高渐离", "assets/characters/xuenv.jpg", "assets/characters/gaojianli.jpg"),
]
BG = (28, 48, 56)        # 深黛青
CARD = (38, 62, 70)
TITLE_C = (232, 238, 233)  # 月白
SUB_C = (160, 184, 183)
ACCENT = (95, 130, 133)    # 苍青
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

PW, PH = 264, 587          # phone preview size (9:20)
GAP_IMG = 14
CELL_W = PW * 2 + GAP_IMG + 36
CELL_H = PH + 92
COLS, ROWS = 3, 3
MARGIN, GAP = 48, 28
HEADER = 132
W = MARGIN * 2 + CELL_W * COLS + GAP * (COLS - 1)
H = HEADER + CELL_H * ROWS + GAP * (ROWS - 1) + MARGIN

canvas = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(canvas)
d.text((MARGIN, 40), "秦时明月 · 山河入梦", font=ImageFont.truetype(SERIF, 44), fill=TITLE_C)
d.text((MARGIN, 96), "九套安装包预览：主包 + 四组合（剑圣 / 流沙 / 阴阳 / 霜雪）+ 四季（春 / 夏 / 秋 / 冬），每套为锁屏 + 桌面",
       font=ImageFont.truetype(SANS, 22), fill=SUB_C)

def phone(path):
    im = ImageOps.fit(Image.open(ROOT / path).convert("RGB"), (PW, PH), Image.LANCZOS)
    mask = Image.new("L", (PW, PH), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, PW - 1, PH - 1], 26, fill=255)
    return im, mask

f_name = ImageFont.truetype(SERIF, 30)
f_sub = ImageFont.truetype(SANS, 21)
for i, (name, sub, lock, home) in enumerate(PACKAGES):
    cx = MARGIN + (i % COLS) * (CELL_W + GAP)
    cy = HEADER + (i // COLS) * (CELL_H + GAP)
    d.rounded_rectangle([cx, cy, cx + CELL_W - 1, cy + CELL_H - 1], 24, fill=CARD)
    for j, p in enumerate((lock, home)):
        im, mask = phone(p)
        canvas.paste(im, (cx + 18 + j * (PW + GAP_IMG), cy + 18), mask)
    ty = cy + 18 + PH + 14
    d.text((cx + 20, ty), name, font=f_name, fill=TITLE_C)
    nw = d.textlength(name, font=f_name)
    d.text((cx + 20 + nw + 16, ty + 7), sub, font=f_sub, fill=SUB_C)

out = ROOT / "docs/previews-packages.jpg"
canvas.save(out, "JPEG", quality=90)
print(out, canvas.size)
