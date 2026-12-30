"""Generate a preview sheet of all 60 icons, extracted from the main .mtz."""
import io, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
NAMES = [
    ("com.android.settings", "设置"), ("com.miui.weather2", "天气"),
    ("com.android.calendar", "日历"), ("com.android.fileexplorer", "文件"),
    ("com.android.camera", "相机"), ("com.miui.gallery", "相册"),
    ("com.android.contacts", "通讯录"), ("com.android.mms", "短信"),
    ("com.android.deskclock", "时钟"), ("com.miui.notes", "笔记"),
    ("com.tencent.mm", "微信"), ("com.eg.android.AlipayGphone", "支付宝"),
    ("com.android.dialer", "拨号"), ("com.android.browser", "浏览器"),
    ("com.miui.player", "音乐"), ("com.miui.video", "视频"),
    ("com.autonavi.minimap", "高德地图"), ("com.android.email", "邮件"),
    ("com.xiaomi.market", "应用商店"), ("com.miui.securitycenter", "安全中心"),
    ("com.miui.backup", "备份"), ("com.android.soundrecorder", "录音机"),
    ("com.miui.compass", "指南针"), ("com.miui.calculator", "计算器"),
    ("com.android.providers.downloads.ui", "下载"), ("com.android.thememanager", "主题"),
    ("com.miui.bugreport", "反馈"), ("com.xiaomi.scanner", "扫一扫"),
    ("com.tencent.mobileqq", "QQ"), ("com.ss.android.ugc.aweme", "抖音"),
    ("com.taobao.taobao", "淘宝"), ("com.mipay.wallet", "钱包"),
    ("com.unionpay", "云闪付"), ("com.MobileTicket", "铁路12306"),
    ("ctrip.android.view", "携程"), ("com.meituan.android.pt.homepage", "美团"),
    ("me.ele", "饿了么"), ("com.mi.health", "小米运动健康"),
    ("com.miui.personalassistant", "负一屏"), ("com.duokan.reader", "多看阅读"),
    ("com.ss.android.article.news", "今日头条"), ("com.google.android.apps.translate", "翻译"),
    ("com.baidu.netdisk", "百度网盘"), ("com.dynamixsoftware.printershare", "打印"),
    ("com.tencent.tmgp.sgame", "王者荣耀"), ("com.miui.mediaeditor", "剪辑"),
    ("cn.wps.moffice_eng", "WPS"), ("com.microsoft.office.excel", "Excel"),
    ("com.microsoft.office.powerpoint", "PPT"), ("com.adobe.reader", "PDF阅读"),
    ("com.rarlab.rar", "RAR"), ("com.termux", "Termux"),
    ("com.miui.vpn", "VPN"), ("com.android.bluetooth", "蓝牙"),
    ("com.miui.wifi", "WiFi"), ("com.miui.flashlight", "手电筒"),
    ("com.miui.qr", "扫码"), ("com.xiaomi.smarthome", "米家"),
    ("com.miui.carlink", "车载互联"), ("com.miui.watch", "手表"),
]
assert len(NAMES) == 60, len(NAMES)

mtz = zipfile.ZipFile(ROOT / "dist/shanhe-rumeng-v0.0.1.mtz")
icons_zip = zipfile.ZipFile(io.BytesIO(mtz.read("icons")))

BG, CARD = (28, 48, 56), (38, 62, 70)
TITLE_C, SUB_C = (232, 238, 233), (160, 184, 183)
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

COLS, ROWS, CELL_W, CELL_H, MARGIN, HEADER = 10, 6, 172, 196, 48, 132
W = MARGIN * 2 + CELL_W * COLS
H = HEADER + CELL_H * ROWS + MARGIN
canvas = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(canvas)
d.text((MARGIN, 40), "百家纹章 · 60 图标", font=ImageFont.truetype(SERIF, 44), fill=TITLE_C)
d.text((MARGIN, 96), "墨家 / 道家 / 阴阳家 / 帝国四系列，192×192 全不透明方图，由桌面套圆角；日历与天气为动态图标",
       font=ImageFont.truetype(SANS, 22), fill=SUB_C)
f_lab = ImageFont.truetype(SANS, 22)

for i, (pkg, label) in enumerate(NAMES):
    cx = MARGIN + (i % COLS) * CELL_W + CELL_W // 2
    cy = HEADER + (i // COLS) * CELL_H
    ic = Image.open(io.BytesIO(icons_zip.read(f"res/drawable-xxhdpi/{pkg}.png"))).convert("RGBA")
    ic = ic.resize((120, 120), Image.LANCZOS)
    mask = Image.new("L", (120, 120), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 119, 119], 28, fill=255)
    canvas.paste(ic, (cx - 60, cy + 10), mask)
    d.text((cx, cy + 152), label, font=f_lab, fill=TITLE_C, anchor="mm")

out = ROOT / "docs/previews-icons.jpg"
canvas.save(out, "JPEG", quality=92)
print(out, canvas.size)
