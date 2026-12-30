# 鸟白岛 · 触屏与 Web 导出 0.4.1

本目录为 Godot 4.4.1 原岛屿场景的浏览器外壳，实际地图、地形、角色碰撞与交互仍在原项目里。桌面原生版启动方式不变。没有把项目证明图、工程原稿、动画原片或原作音频作为网页素材。

## 操作

- 默认从渡船码头出发。按住左下摇杆移动，右侧滑动转头；可以同时操作。点右下按钮切换走／跑，松手即停。
- 右上地图可以双指缩放、拖动和定位。下方或右侧的地点可滚动选择，共 29 处，清单见 `web/stops.json`。传送前检查水面、碰撞和完整角色的落脚空间；没有空间时保留原位。
- 靠近校门、池畔铁网、梯子、校舍天窗、阁楼邻窗时，点亮起的动作按钮。攀越使用原版 E 键对应的状态机，没有在行走模式增加跨墙跳跃。
- 右上菜单可开关上学引路，切换光照、飞行、全岛鸟瞰、取景、画质、灵敏度及返回起点。飞行显示升降按钮；隐藏界面后轻点场景恢复。
- 电脑点画面捕获鼠标，Esc 释放，WASD 移动，Shift 奔跑，E 互动，M 地图，T 光照，G 引路，F 飞行，空格上升，Ctrl / Q 下降，V 鸟瞰，L 灯塔，J 海湾，H 隐藏界面。
- 可直接打开 `?start=canteen`（食堂）、`?start=shrine`（神社）、`?start=tower`（灯塔）、`?start=strand`（海岬沙口）、`?start=portterrace`（港后坡村）、`?start=ridgegate`（加藤家院门）、`?start=oshop`（小卖铺，旧链接 `?start=shop` 仍有效）、`?start=poolside`（池畔铁网）、`?start=dormer`（屋顶天窗）、`?start=attic`（阁楼看海）、`?start=gateexit`（校门下坡）、`?start=marinaview`（旧墙反馈机位），不传参数是正常码头入口。

## 重新构建与核验

在项目根目录使用 Bash、Python 3.10+（仅标准库，不要开优化模式）、[Godot 4.4.1 官方稳定版](https://godotengine.org/download/archive/4.4.1-stable/) 的标准编辑器与对应导出模板。先在该编辑器的「管理导出模板」里装好同版本模板，必须包含 `web_nothreads_release.zip`。没有 Node、npm 或 CDN 运行依赖。保留 `web/.gdignore`，以免编辑器导入网页源文件。以下在 Linux 下执行：

```sh
export GODOT_BIN=godot  # 或编辑器可执行文件的绝对路径
python3 web/source_id.py
bash web/build.sh
python3 web/verify_package.py exports/pages.zip exports/engine/export
"$GODOT_BIN" --headless --audio-driver Dummy --path "$PWD/exports/engine/stage" --fixed-fps 60 --script "$PWD/web/check_anchors.gd"
python3 -m http.server 8080 --bind 127.0.0.1 --directory exports/pages
```

在本机打开 `http://127.0.0.1:8080/?start=portterrace`。手机需通过 HTTPS 访问发布站点，支持 WebGL 2、WebAssembly、Pointer Events 及 gzip DecompressionStream。初次游戏资源下载约 160 MiB，建议使用 Wi-Fi。首屏可见进度；如设备内存紧张，关闭其他标签页，进入菜单选择「流畅」。不含离线模式。

- `web/build.sh` 仅把运行所需文件复制到隔离的 `exports/engine/stage`。也可设 `KAMOME_WORK` 和 `KAMOME_RELEASE` 两个独立、可写的绝对路径，分别替代默认的 `exports/engine` 和 `exports/pages`。不要指向工程根目录、用户资料或已有其他文件的目录。发现过期输入时，切换到干净的构建目录。
- Web 导出使用 [Godot 的单线程模板](https://docs.godotengine.org/en/4.4/tutorials/export/exporting_for_web.html)，同时提供 ETC2 和 S3TC 纹理；构建暂存区单独调整触控映射、窗口及阴影，不改桌面版存档目录或启动方式。版本 0.4.1 保留手感设置 `kamome.look`、`kamome.quality`。校区引导只指向仍可走的北岸校路。
- 构建检查海堤文件、港后 14 户、校区附属构件脚本、食堂、神社及灯塔坡岸模型、地图 29 个落点及其 ID。页面中的 `manifest.source` 应与 `python3 web/source_id.py` 一致。它是运行输入的 SHA-256 指纹，不是 Git 提交号或整个 ZIP 的校验码；导出环境差异可造成包字节不同。不要在更新实际地形或模型后跳过验证。
- 构建脚本自动执行 `verify_package.py`。它复原 WASM 和 PCK，校验压缩前后分片及 Godot 导出文件，读取 PCK 内部目录并检查允许发布的运行资源、纹理和关键脚本。每个传输分片以 6 MiB 原始数据为上限；站点文件严格小于 [Cloudflare Pages 的单文件上限](https://developers.cloudflare.com/pages/platform/limits/)。
- 只部署 `exports/pages/` 的内容或 `exports/pages.zip`，包括 `_headers` 和 `NOTICE.txt`。不上传工程、暂存区、导出原件、测试资料或生成的 `pages.files.json` 明细。网页仅在同源缓存验证通过的分片，存储不可用时回退到 HTTP 缓存。不要把这个压缩包当桌面工程备份。

## 验收建议

1. 上述无头脚本应报告 `ANCHORS 29/29`，验证与网页选点相同的水面、胶囊落脚和站立检查。
2. 在预览站用横竖屏分别打开港后坡村、加藤家院门和默认码头。持续移动时用另一指转头，切换奔跑，松手应停。打开地图或菜单、切到后台再返回，不应持续移动。
3. 在地图拖动、缩放和定位，试选校门、池畔铁网及屋顶天窗，检查动作键、画质、灵敏度及重新进入后的设置。确认旧书签 `?start=shop` 可用。最终在实体手机检查发热、内存和帧率；无头检查不能替代手机实测。
