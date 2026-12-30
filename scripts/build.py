#!/usr/bin/env python3
"""Build the 纵横天下 (Zongheng) HyperOS/MIUI theme .mtz package.

Usage:
    pip install Pillow
    python3 scripts/build.py

Output: dist/shanhe-rumeng-v<VERSION>.mtz

Design: original guofeng twin-swordsmen theme. Lockscreen = white-robed
swordsman / pale moon; launcher = black-red swordsman / blood moon;
icons = dark textured base, antique-gold double frame, auspicious-cloud
motif, gold line symbols. All artwork is original; no third-party IP.
"""
import io
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
VERSION = "0.0.1"
TITLE = "山河入梦"
DESIGNER = "李白"

# Icon sheets in assets/icon-sheets/, icons listed row-major.
# sheet-01 is 3x4 (core), the rest are 4x4.
SHEETS = [
    ("sheet-v2-01-core8.jpg", 4, 2, [
        "com.android.camera", "com.miui.gallery", "com.android.contacts",
        "com.android.mms", "com.android.deskclock", "com.miui.notes",
        "com.tencent.mm", "com.eg.android.AlipayGphone",
    ]),
    ("sheet-v2-02-system.jpg", 4, 4, [
        "com.android.dialer", "com.android.browser", "com.miui.player",
        "com.miui.video", "com.autonavi.minimap", "com.android.email",
        "com.xiaomi.market", "com.miui.securitycenter", "com.miui.backup",
        "com.android.soundrecorder", "com.miui.compass", "com.miui.calculator",
        "com.android.providers.downloads.ui", "com.android.thememanager",
        "com.miui.bugreport", "com.xiaomi.scanner",
    ]),
    ("sheet-v2-03-life.jpg", 4, 4, [
        "com.tencent.mobileqq", "com.ss.android.ugc.aweme", "com.taobao.taobao",
        "com.mipay.wallet", "com.unionpay", "com.MobileTicket",
        "ctrip.android.view", "com.meituan.android.pt.homepage",
        "me.ele", "com.mi.health", "com.miui.personalassistant",
        "com.duokan.reader", "com.ss.android.article.news",
        "com.google.android.apps.translate", "com.baidu.netdisk",
        "com.dynamixsoftware.printershare",
    ]),
    ("sheet-v2-04-tools.jpg", 4, 4, [
        "com.tencent.tmgp.sgame", "com.miui.mediaeditor", "cn.wps.moffice_eng",
        "com.microsoft.office.excel", "com.microsoft.office.powerpoint",
        "com.adobe.reader", "com.rarlab.rar", "com.termux",
        "com.miui.vpn", "com.android.bluetooth", "com.miui.wifi",
        "com.miui.flashlight", "com.miui.qr", "com.xiaomi.smarthome",
        "com.miui.carlink", "com.miui.watch",
    ]),
]

# Icon masters (墨家/道家/阴阳家/帝国) override sheet crops.
MASTERS = {
    "com.android.settings": "settings-mojia.png",
    "com.miui.weather2": "weather-daojia.png",
    "com.android.calendar": "calendar-yinyangjia.png",
    "com.android.fileexplorer": "files-diguo.png",
}


def bands(values, thresh, min_width=120):
    out, start = [], None
    for i, v in enumerate(values):
        if v > thresh and start is None:
            start = i
        if v <= thresh and start is not None:
            if i - start > min_width:
                out.append((start, i))
            start = None
    return out


def extract_icons(sheet_path, cols):
    """Crop icons from a design sheet by detecting dark icon blocks."""
    img = Image.open(sheet_path).convert("RGB")
    gray = img.convert("L")
    w, h = gray.size
    px = gray.load()
    step = 2
    col_dark = [0] * (w // step)
    row_dark = [0] * (h // step)
    for yi, y in enumerate(range(0, h, step)):
        for xi, x in enumerate(range(0, w, step)):
            if px[x, y] < 150:
                col_dark[xi] += 1
                row_dark[yi] += 1
    col_bands = [(a * step, b * step) for a, b in bands(col_dark, thresh=h // 80, min_width=60)]
    row_bands = [(a * step, b * step) for a, b in bands(row_dark, thresh=w // 80, min_width=60)]
    assert len(col_bands) == cols, f"{sheet_path}: cols {col_bands}"
    icons = []
    for y0, y1 in row_bands:
        for x0, x1 in col_bands:
            crop = img.crop((x0, y0, x1, y1)).resize((192, 192), Image.LANCZOS).convert("RGBA")
            mask = Image.new("L", (192, 192), 0)
            ImageDraw.Draw(mask).rounded_rectangle([2, 2, 190, 190], radius=44, fill=255)
            crop.putalpha(mask)
            icons.append(crop)
    return icons


def extract_grid(sheet_path, cols, rows):
    """Crop icons by detecting each icon's actual bounds on the sheet.

    Generated sheets do not place icons on a perfect grid, so fixed-cell
    cropping leaves white background slivers and misaligned icons. Instead
    project a foreground mask onto both axes to find the icon bands, then
    crop a square from each band's top-left (the extra height is the drop
    shadow below the icon body).
    """
    img = Image.open(sheet_path).convert("RGB")
    w, h = img.size
    corners = [img.getpixel(p) for p in
               [(8, 8), (w - 9, 8), (8, h - 9), (w - 9, h - 9)]]
    bg = tuple(sorted(c[i] for c in corners)[1] for i in range(3))
    small = img.resize((w // 2, h // 2))
    px = small.load()
    sw, sh = small.size
    col_count = [0] * sw
    row_count = [0] * sh
    for y in range(sh):
        for x in range(sw):
            p = px[x, y]
            if max(abs(p[0] - bg[0]), abs(p[1] - bg[1]), abs(p[2] - bg[2])) > 16:
                col_count[x] += 1
                row_count[y] += 1

    def bands(profile, expected):
        out, start, gap, last = [], None, 0, 0
        for i, v in enumerate(profile):
            if v > 4:
                if start is None:
                    start = i
                gap, last = 0, i
            elif start is not None:
                gap += 1
                if gap > 9:
                    out.append((start * 2, last * 2))
                    start = None
        if start is not None:
            out.append((start * 2, last * 2))
        assert len(out) == expected, f"{sheet_path}: bands {out} != {expected}"
        return out

    col_bands = bands(col_count, cols)
    row_bands = bands(row_count, rows)
    icons = []
    for y0, _y1 in row_bands:
        for x0, x1 in col_bands:
            # Band includes the drop shadow; inset past the pale shadow
            # crescent so no sheet background shows inside the mask.
            band = x1 - x0
            inset = int(band * 0.038)
            size = band - inset * 2
            crop = img.crop((x0 + inset, y0 + inset,
                             x0 + inset + size, y0 + inset + size))
            crop = crop.resize((192, 192), Image.LANCZOS).convert("RGB")
            crop = ImageEnhance.Brightness(crop).enhance(1.06)
            crop = ImageEnhance.Color(crop).enhance(1.12)
            # Fully opaque square: scale up so the icon body fills the
            # corners (transparent corners show as blanks on launchers
            # that composite on white); the launcher applies its mask.
            big = crop.resize((216, 216), Image.LANCZOS)
            crop = big.crop((12, 12, 204, 204)).convert("RGBA")
            icons.append(crop)
    return icons


def jpeg_bytes(img, quality=92):
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=quality)
    return buf.getvalue()


def png_bytes(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def fancy_bg(icon):
    """Static icon with a darkened centre panel for dynamic text."""
    bg = icon.resize((168, 168)).convert("RGBA")
    overlay = Image.new("RGBA", (168, 168), (0, 0, 0, 0))
    ImageDraw.Draw(overlay).rounded_rectangle([18, 18, 150, 150], radius=30, fill=(10, 10, 16, 165))
    bg.alpha_composite(overlay)
    return bg


INK = (16, 27, 30, 255)
INK_SOFT = (28, 48, 56, 255)
GOLD =  (74, 107, 110, 255)
GOLD_DIM =  (74, 107, 110, 160)
CREAM = (232, 237, 240, 255)


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(4))


def _gradient(w, h, top, bottom):
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=_lerp(top, bottom, y / max(h - 1, 1)))
    return img


def _clouds(img, alpha=46):
    """Auspicious-cloud line motif, bottom-right, low alpha gold."""
    w, h = img.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    gold = (181, 200, 208, alpha)
    for cx, cy, r in [(w - 40, h - 30, 90), (w - 130, h - 16, 60), (w - 210, h - 44, 44), (30, h - 20, 54)]:
        d.arc([cx - r, cy - r, cx + r, cy + r], start=180, end=360, fill=gold, width=5)
        d.arc([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2], start=180, end=360, fill=gold, width=4)
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1)))


def _texture(img, seed=7):
    """Fine ink-grain noise + soft vignette for a paper/ink feel."""
    import random
    w, h = img.size
    rnd = random.Random(seed + w * 31 + h)
    noise = Image.new("L", (w // 2 + 1, h // 2 + 1))
    noise.putdata([rnd.randint(112, 144) for _ in range(noise.width * noise.height)])
    noise = noise.resize((w, h)).filter(ImageFilter.GaussianBlur(1))
    img.alpha_composite(Image.merge("RGBA", (noise, noise, noise, noise.point(lambda v: 14))))
    vig = Image.new("L", (w, h), 0)
    ImageDraw.Draw(vig).ellipse([-w // 3, -h // 3, w + w // 3, h + h // 3], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(max(w, h) // 6))
    dark = Image.new("RGBA", (w, h), (0, 0, 0, 90))
    dark.putalpha(vig.point(lambda v: 90 - v * 90 // 255))
    img.alpha_composite(dark)


def panel(w, h, radius, fill, border=GOLD_DIM, weight=3):
    """Ink-gradient panel: double gold frame, cloud motif, top sheen."""
    warm = fill[0] > 60  # pressed / gold states
    if fill == GOLD:
        top, bottom = (150, 178, 180, 255), (110, 142, 145, 255)
    elif warm:
        top, bottom = (96, 128, 132, 255), (64, 92, 98, 255)
    else:
        top = (66, 92, 99, fill[3])
        bottom = (34, 47, 50, fill[3])
    img = _gradient(w, h, top, bottom)
    _texture(img)
    if min(w, h) >= 160:
        _clouds(img, alpha=40 if fill != GOLD else 60)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    img.putalpha(mask.point(lambda v: v * fill[3] // 255))
    d = ImageDraw.Draw(img)
    # top sheen
    sheen = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sheen).rounded_rectangle([2, 2, w - 3, max(h // 3, 8)], radius=radius, fill=(255, 244, 214, 26))
    img.alpha_composite(sheen.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=radius, outline=border, width=2)
    inset = 9
    if w > 120 and h > 90 and radius > 0:
        d.rounded_rectangle([inset, inset, w - inset - 1, h - inset - 1],
                            radius=max(radius - inset, 6), outline=(181, 200, 208, 90), width=1)
    return img


def circle(size, fill, border=GOLD):
    """Radial-ink disc with double gold ring (dial keys / call button)."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    if fill == GOLD:
        top, bottom = (158, 186, 188, 255), (112, 144, 147, 255)
    elif fill[0] > 60:
        top, bottom = (104, 136, 140, 255), (70, 98, 104, 255)
    else:
        top, bottom = (74, 102, 109, 255), (40, 56, 60, 255)
    grad = _gradient(size, size, top, bottom)
    _texture(grad)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([2, 2, size - 3, size - 3], fill=255)
    grad.putalpha(mask)
    img.alpha_composite(grad)
    sheen = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(sheen).ellipse([size // 5, size // 12, size * 4 // 5, size // 2], fill=(255, 244, 214, 34))
    img.alpha_composite(sheen.filter(ImageFilter.GaussianBlur(size // 10)))
    d = ImageDraw.Draw(img)
    d.ellipse([2, 2, size - 3, size - 3], outline=border, width=3)
    inset = size // 14
    d.ellipse([inset, inset, size - inset - 1, size - inset - 1], outline=(181, 200, 208, 110), width=1)
    return img


def wallpaper_panel(name, w, h, darken=0.42, blur=26):
    """Blurred, darkened wallpaper crop so modules match the art."""
    src = Image.open(ROOT / f"assets/wallpaper/{name}") if not name.startswith("..") else Image.open(ROOT / "assets" / name[3:]).convert("RGB")
    scale = max(w / src.width, h / src.height)
    src = src.resize((int(src.width * scale) + 1, int(src.height * scale) + 1), Image.LANCZOS)
    x = (src.width - w) // 2
    y = (src.height - h) // 3
    img = src.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(blur))
    img = ImageEnhance.Brightness(img).enhance(darken)
    img = ImageEnhance.Color(img).enhance(0.82)
    out = img.convert("RGBA")
    _texture(out)
    grad = _gradient(w, h, (10, 8, 14, 40), (10, 8, 14, 150))
    out.alpha_composite(grad)
    return out


# System modules: theme_values.xml lives in assets/modules/<module>/,
# drawables are generated here. Only colours/shapes are replaced; no
# layout dimensions, strings or behaviour are touched, so system
# function is unaffected and switching back to the default theme
# fully restores the stock look. Resource names follow common MIUI
# theme conventions; calibrate against the official editor template
# on a real device (unused names are simply ignored by the engine).
MODULE_DRAWABLES = {
    "com.android.systemui": {
        "qs_tile_background_normal.png": lambda: panel(360, 360, 72, INK_SOFT),
        "qs_tile_background_pressed.png": lambda: panel(360, 360, 72, (52, 82, 88, 255), GOLD),
        "qs_tile_background_off.png": lambda: panel(360, 360, 72, (20, 34, 40, 220)),
        "notification_background.png": lambda: panel(1080, 300, 48, (18, 32, 38, 242)),
        "miui_volume_bg.png": lambda: panel(240, 900, 60, (18, 32, 38, 242)),
    },
    "com.android.contacts": {
        "dialpad_background.png": lambda: wallpaper_panel("../wallpaper-v2/launcher-weizhuang.jpg", 1080, 1400, darken=0.38),
        "dialpad_key_background_normal.png": lambda: circle(240, INK_SOFT),
        "dialpad_key_background_pressed.png": lambda: circle(240, (52, 82, 88, 255)),
        "call_button_background.png": lambda: circle(300, GOLD, GOLD),
    },
    "com.android.mms": {
        "message_bubble_in.png": lambda: panel(720, 240, 56, INK_SOFT),
        "message_bubble_out.png": lambda: panel(720, 240, 56, GOLD, GOLD),
        "conversation_background.png": lambda: wallpaper_panel("../wallpaper-v2/lockscreen-geine.jpg", 1080, 1920, darken=0.34),
    },
    "com.android.settings": {
        "settings_header_background.png": lambda: wallpaper_panel("../wallpaper-v2/lockscreen-geine.jpg", 1080, 520, darken=0.55, blur=18),
        "settings_item_background_normal.png": lambda: panel(1080, 220, 36, INK_SOFT),
        "settings_item_background_pressed.png": lambda: panel(1080, 220, 36, (52, 82, 88, 255), GOLD),
    },
    "framework-miui-res": {
        "miui_btn_default_normal.png": lambda: panel(600, 180, 90, INK_SOFT),
        "miui_btn_default_pressed.png": lambda: panel(600, 180, 90, (52, 82, 88, 255), GOLD),
        "miui_dialog_background.png": lambda: panel(900, 700, 64, (20, 34, 40, 255)),
        "miui_progress_bar.png": lambda: panel(800, 36, 18, GOLD, GOLD, 1),
    },
    "com.miui.home": {
        "dock_background.png": lambda: panel(1200, 320, 80, (16, 28, 34, 200)),
        "folder_background.png": lambda: wallpaper_panel("../wallpaper-v2/launcher-weizhuang.jpg", 900, 900, darken=0.45),
        "search_bar_background.png": lambda: panel(1000, 180, 90, (18, 32, 38, 220)),
    },
}


def module_bytes(name):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as mz:
        values = ROOT / f"assets/modules/{name}/theme_values.xml"
        mz.writestr("theme_values.xml", values.read_bytes())
        for filename, make in MODULE_DRAWABLES[name].items():
            mz.writestr(f"res/drawable-xxhdpi/{filename}", png_bytes(make()))
    return buf.getvalue()


def main():
    lock = Image.open(ROOT / "assets/wallpaper-v2/lockscreen-geine.jpg").convert("RGB")
    home = Image.open(ROOT / "assets/wallpaper-v2/launcher-weizhuang.jpg").convert("RGB")
    icons = {}
    for filename, cols, rows, packages in SHEETS:
        crops = extract_grid(ROOT / "assets/icon-sheets-v2" / filename, cols, rows)
        assert len(crops) == len(packages), f"{filename}: {len(crops)} != {len(packages)}"
        icons.update(zip(packages, crops))
    for pkg, filename in MASTERS.items():
        master = Image.open(ROOT / "assets/icon-sheets-v2" / filename).convert("RGB")
        master = ImageEnhance.Brightness(master).enhance(1.06)
        master = ImageEnhance.Color(master).enhance(1.12)
        icons[pkg] = master.resize((192, 192), Image.LANCZOS).convert("RGBA")
    print(f"icons: {len(icons)}")

    description = f'''<?xml version="1.0" encoding="UTF-8"?>
<MIUI-Theme>
    <title>{TITLE}</title>
    <designer>{DESIGNER}</designer>
    <author>{DESIGNER}</author>
    <version>{VERSION}</version>
    <uiVersion>17</uiVersion>
    <miuiAdapterVersion><![CDATA[2.0]]></miuiAdapterVersion>
    <description>剑影千年·百家争鸣：盖聂锁屏、卫庄桌面、百家纹章图标、动态日历天气、百家世界系统模块。</description>
</MIUI-Theme>
'''
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    out = dist / f"shanhe-rumeng-v{VERSION}.mtz"
    # Preview pages shown in the theme app: lockscreen with clock,
    # launcher with real icons + dock, and a full 60-icon overview.
    from PIL import ImageFont
    def _load(candidates, size):
        for path in candidates:
            if Path(path).exists():
                return ImageFont.truetype(path, size)
        return ImageFont.load_default(size)
    def _font(size):
        return _load(["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
                      "/System/Library/Fonts/PingFang.ttc",
                      "/System/Library/Fonts/STHeiti Medium.ttc"], size)
    def _serif(size):
        return _load(["/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
                      "/System/Library/Fonts/Supplemental/Songti.ttc",
                      "/System/Library/Fonts/PingFang.ttc"], size)
    lock_prev = lock.resize((540, 1200)).copy()
    d = ImageDraw.Draw(lock_prev)
    d.text((270, 150), "21:49", font=_font(84), fill=(28, 48, 56), anchor="mm")
    d.text((270, 215), "12月29日 星期二", font=_font(28), fill= (74, 107, 110), anchor="mm")
    d.text((270, 1090), "剑未出鞘，天下已静。", font=_serif(26), fill=(201, 212, 214), anchor="mm")
    home_prev = home.resize((540, 1200)).copy()
    d = ImageDraw.Draw(home_prev)
    grid = ["com.android.settings", "com.android.camera", "com.miui.gallery", "com.tencent.mm",
            "com.android.calendar", "com.miui.weather2", "com.eg.android.AlipayGphone", "com.android.mms",
            "com.tencent.mobileqq", "com.ss.android.ugc.aweme", "com.taobao.taobao", "com.miui.notes",
            "com.android.deskclock", "com.android.fileexplorer", "com.autonavi.minimap", "com.miui.player"]
    labels = ["设置", "相机", "相册", "微信", "日历", "天气", "支付宝", "短信",
              "QQ", "抖音", "淘宝", "笔记", "时钟", "文件", "地图", "音乐"]
    for i, (pkg, lab) in enumerate(zip(grid, labels)):
        cx, cy = 78 + (i % 4) * 128, 190 + (i // 4) * 168
        ic = icons[pkg].resize((104, 104))
        home_prev.paste(ic, (cx - 52, cy - 52), ic)
        d.text((cx, cy + 72), lab, font=_font(24), fill=(201, 212, 214), anchor="mm")
    d.text((78, 358), "29", font=_font(44), fill=(28, 48, 56), anchor="mm")
    d.text((206, 358), "2℃", font=_font(36), fill=(28, 48, 56), anchor="mm")
    d.rounded_rectangle([24, 1040, 516, 1160], radius=36, fill=(28, 48, 56))
    for i, pkg in enumerate(["com.android.dialer", "com.android.contacts",
                             "com.android.browser", "com.android.camera"]):
        ic = icons[pkg].resize((88, 88))
        home_prev.paste(ic, (52 + i * 124, 1056), ic)
    icons_prev = Image.new("RGB", (1080, 1080), (16, 27, 30))
    d = ImageDraw.Draw(icons_prev)
    d.text((540, 56), "百家纹章 · 60 图标", font=_serif(44), fill=(201, 212, 214), anchor="mm")
    for i, pkg in enumerate(icons):
        cx, cy = 90 + (i % 10) * 100, 170 + (i // 10) * 140
        ic = icons[pkg].resize((84, 84))
        icons_prev.paste(ic, (cx - 42, cy - 42), ic)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("description.xml", description)
        z.writestr("wallpaper/default_wallpaper.jpg", jpeg_bytes(home, 94))
        z.writestr("wallpaper/default_lock_wallpaper.jpg", jpeg_bytes(lock, 94))
        z.writestr("preview/preview_lockscreen_0.jpg", jpeg_bytes(lock_prev, 90))
        z.writestr("preview/preview_launcher_0.jpg", jpeg_bytes(home_prev, 90))
        z.writestr("preview/preview_icons_0.jpg", jpeg_bytes(icons_prev, 90))
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as iz:
            for pkg, icon in icons.items():
                iz.writestr(f"res/drawable-xxhdpi/{pkg}.png", png_bytes(icon))
            # Dynamic (fancy) icons: calendar shows date/weekday,
            # weather shows live temperature/description via MAML.
            for pkg in ("com.android.calendar", "com.miui.weather2"):
                manifest = ROOT / f"assets/fancy-icons/{pkg}/manifest.xml"
                iz.writestr(f"fancy_icons/{pkg}/manifest.xml", manifest.read_bytes())
                iz.writestr(f"fancy_icons/{pkg}/bg.png", png_bytes(fancy_bg(icons[pkg])))
                for extra in sorted((ROOT / f"assets/fancy-icons/{pkg}").glob("bg_*.png")):
                    iz.writestr(f"fancy_icons/{pkg}/{extra.name}", extra.read_bytes())
        z.writestr("icons", buf.getvalue())
        # System modules (control centre, dialer, SMS, settings, ...)
        for name in MODULE_DRAWABLES:
            z.writestr(name, module_bytes(name))
        # MAML lockscreen (clock/date/weekday over the swordsman art)
        z.writestr("lockscreen/advance/manifest.xml",
                   (ROOT / "assets/lockscreen/manifest.xml").read_bytes())
        z.writestr("lockscreen/advance/wallpaper.jpg", jpeg_bytes(lock, 92))
        for extra in sorted((ROOT / "assets/lockscreen").glob("*.png")):
            z.writestr(f"lockscreen/advance/{extra.name}", extra.read_bytes())
    print(f"built {out} ({out.stat().st_size / 1024 / 1024:.1f} MB)")


if __name__ == "__main__":
    main()
