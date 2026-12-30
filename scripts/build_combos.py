"""Build 4 character-combo variants from the main .mtz by swapping wallpapers."""
import io, zipfile
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
COMBOS = [
    ("jiansheng", "山河入梦·剑圣篇", "assets/wallpaper-v2/lockscreen-geine.jpg",
     "assets/characters/duanmurong.jpg", "剑未出鞘，天下已静。"),
    ("liusha", "山河入梦·流沙篇", "assets/wallpaper-v2/launcher-weizhuang.jpg",
     "assets/characters/baifeng.jpg", "纵横天下，谁与争锋。"),
    ("yinyang", "山河入梦·阴阳篇", "assets/characters/shaosiming.jpg",
     "assets/characters/dasiming.jpg", "花开叶落，皆是天意。"),
    ("shuangxue", "山河入梦·霜雪篇", "assets/characters/xuenv.jpg",
     "assets/characters/gaojianli.jpg", "一曲阳春，白雪无痕。"),
    ("spring", "山河入梦·春", "assets/characters/duanmurong.jpg",
     "assets/characters/gaoyue.jpg", "花开叶落，皆是天意。"),
    ("summer", "山河入梦·夏", "assets/characters/tianming.jpg",
     "assets/wallpaper-v2/lockscreen-geine.jpg", "少年意气，剑指山河。"),
    ("autumn", "山河入梦·秋", "assets/characters/shaosiming.jpg",
     "assets/wallpaper-v2/launcher-weizhuang.jpg", "纵横天下，谁与争锋。"),
    ("winter", "山河入梦·冬", "assets/characters/xuenv.jpg",
     "assets/characters/gaojianli.jpg", "水寒琴冷，知音难觅。"),
]
def jpeg(path, size=None, q=90):
    im = Image.open(ROOT / path).convert("RGB")
    if size: im = im.resize(size, Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=q); return buf.getvalue()
mains = sorted((ROOT / "dist").glob("shanhe-rumeng-v*.mtz"),
               key=lambda p: p.stat().st_mtime)
if not mains:
    raise SystemExit("dist/ 下没有主包，先运行 python3 scripts/build.py")
src = zipfile.ZipFile(mains[-1])
for slug, title, lock, home, sig in COMBOS:
    out = ROOT / f"dist/shanhe-rumeng-{slug}.mtz"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in src.namelist():
            data = src.read(name)
            if name == "wallpaper/default_lock_wallpaper.jpg": data = jpeg(lock)
            elif name == "wallpaper/default_wallpaper.jpg": data = jpeg(home)
            elif name == "preview/preview_lockscreen_0.jpg": data = jpeg(lock, (540, 1200), 88)
            elif name == "preview/preview_launcher_0.jpg": data = jpeg(home, (540, 1200), 88)
            elif name == "lockscreen/advance/wallpaper.jpg": data = jpeg(lock)
            elif name == "lockscreen/advance/manifest.xml":
                data = data.decode().replace("剑未出鞘，天下已静。", sig).encode()
            elif name == "description.xml":
                data = data.decode().replace("<title>山河入梦</title>", f"<title>{title}</title>").encode()
            z.writestr(name, data)
    print(out.name, f"{out.stat().st_size/1e6:.1f} MB")
