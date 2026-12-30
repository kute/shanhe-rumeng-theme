# 秦时明月 · 山河入梦

> 剑影千年 · 百家争鸣

小米 / Redmi 手机主题，目标机型 **Redmi K60 Pro**（1440×3200，HyperOS，uiVersion 17）。

3D 国漫质感 + 中国水墨山水 + 现代高端手机 UI。清新而不寡淡，唯美而不浮夸，古典而不陈旧，精致而不繁杂。

当前版本：**v0.0.1**（2026-12-29 定版）

![全屏预览](docs/previews-all-sheet1.jpg)

## 内容

- **锁屏**：盖聂「剑圣 · 明月照山河」。百变锁屏（MAML）含时钟/日期/星期、签名「剑未出鞘，天下已静。」及月光呼吸、薄雾流动、松针飘落动画（10fps 低功耗）
- **桌面**：卫庄「横剑 · 鲨齿破苍穹」，Dock / 文件夹 / 搜索框半透明黛青
- **60 图标「百家纹章」**：墨家（机关齿轮）/ 道家（云纹山水）/ 阴阳家（星辰花叶）/ 帝国（印章铜纹）四系列，192×192 全不透明方图由桌面套圆角；微信/QQ/抖音/淘宝/支付宝保留品牌辨识
- **动态图标**：日历显示月/日/星期（周末朱砂）；天气显示实时温度与现象，并按天气代码自动切换晴/多云/雨/雪山水场景；均有静态兜底
- **系统模块「百家世界」**：控制中心（墨家机关城）、通知栏（小圣贤庄）、音量面板（水寒琴音）、拨号（纵横剑道）、通讯录（百家名录）、短信（飞鸽传书）、设置（道家山门）、全局框架、桌面
- **人物壁纸**：盖聂、卫庄、端木蓉、高月、少司命、雪女、荆天明、高渐离、白凤、大司命共 10 张，左下角带与背景匹配的宋体小字名字

![60 图标预览](docs/previews-icons.jpg)

## 安装包与切换

主题本体只有一个安装包，其余 8 个是可选的换壁纸变体包（图标与系统模块相同，只换锁屏/桌面人物与锁屏签名）。**不必全部安装**，想换人物时导入对应包并应用即可，导入过的包会留在主题列表里供切换。

![九套安装包预览](docs/previews-packages.jpg)

| 包 | 锁屏 | 桌面 |
|---|---|---|
| `shanhe-rumeng-v0.0.1.mtz`（主包） | 盖聂 | 卫庄 |
| `shanhe-rumeng-jiansheng.mtz`（剑圣篇） | 盖聂 | 端木蓉 |
| `shanhe-rumeng-liusha.mtz`（流沙篇） | 卫庄 | 白凤 |
| `shanhe-rumeng-yinyang.mtz`（阴阳篇） | 少司命 | 大司命 |
| `shanhe-rumeng-shuangxue.mtz`（霜雪篇） | 雪女 | 高渐离 |
| `shanhe-rumeng-spring.mtz`（春） | 端木蓉 | 高月 |
| `shanhe-rumeng-summer.mtz`（夏） | 荆天明 | 盖聂 |
| `shanhe-rumeng-autumn.mtz`（秋） | 少司命 | 卫庄 |
| `shanhe-rumeng-winter.mtz`（冬） | 雪女 | 高渐离 |

下载：到本仓库 [Releases](../../releases) 下载 `.mtz` 安装包（由 GitHub Actions 自动构建发布），或按下方「构建」自行打包。

导入方法：「主题壁纸」→ 我的 → 导入主题，选择 `.mtz` 文件（确认扩展名为 `.mtz`，聊天附件下载可能丢扩展名，需改回）。


## 色板（深黛青定版）

| 名称 | 色值 | 用途 |
|---|---|---|
| 月白 | `#C9D4D6` | 文字 / 高光 |
| 苍青 | `#4A6B6E` | 主强调 |
| 黛青 | `#1C3038` | 面板 / 深底 |
| 竹墨 | `#101B1E` | 最深底 |
| 雪青 | `#87A3AD` | 次级文字 |
| 幽紫 | `#77718D` | 阴阳家点缀 |
| 朱砂 | `#A94D46` | 印章 / 周末 |
| 淡金 | `#C6AD7B` | 极少量点缀 |

材质：宣纸纹理、玉石、水墨晕染、半透明青玻璃、低对比青铜。壁纸经两档调暗加深，图标亮度为原稿 106%。

## 构建

```bash
pip install Pillow
python3 scripts/build.py         # 主包 dist/shanhe-rumeng-v0.0.1.mtz
python3 scripts/build_combos.py  # 4 组合包 + 4 四季包
python3 scripts/preview_all.py   # 11 屏预览图 docs/previews-all/
python3 scripts/preview_icons.py    # 60 图标预览 docs/previews-icons.jpg
python3 scripts/preview_packages.py # 九套安装包预览 docs/previews-packages.jpg
```

构建脚本只依赖 Pillow。图标从设计稿按实际边界检测切图（自动去投影白边），系统模块 drawable 与预览图均由脚本生成，可复现。

## 项目结构

```
assets/
  wallpaper-v2/    盖聂锁屏 / 卫庄桌面壁纸
  characters/      8 张人物扩展壁纸
  icon-sheets-v2/  图标母版 + 4 张设计稿（60 图标）
  fancy-icons/     动态日历 / 天气 MAML 与四季场景图
  lockscreen/      百变锁屏 MAML 与动画资源
  modules/         6 个系统模块 theme_values.xml
scripts/           build.py / build_combos.py / preview_all.py / preview_icons.py / preview_packages.py
docs/              设计文档、模块清单、预览图
PRINCIPLES.md      设计原则（P1–P8）
GOALS.md           项目目标（G1–G4）
dist/              构建产物（.mtz，不入库）
```

## 设计原则

- 只替换资源，不改原生布局、尺寸、字符串、交互逻辑、字体与开机动画，**不影响系统功能**，切回默认主题完全还原
- 不 Root、不破解主题 App
- 不适配官方规范禁止的 QQ / 微信 / 相册内部模块；第三方 App 只换桌面图标

## 版权说明

本主题为个人学习与自用作品，人物形象灵感来源于动画《秦时明月》，相关 IP 权利归原权利方所有。未经授权请勿用于商业用途或上架分发。代码采用 MIT 许可（见 LICENSE），美术素材版权归作者所有。
