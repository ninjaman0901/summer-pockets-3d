# 鸟白岛 v0.3｜漫游与构建

[从渡口出发](https://kamome.eu.cc/) · [港后坡村](https://kamome.eu.cc/?start=portterrace) · [加藤家院外](https://kamome.eu.cc/?start=ridgegate) · [海盗船海湾](https://kamome.eu.cc/?start=piratecove)

v0.3 将港后坡村、村路和室内改动带到移动浏览器。桌面和网页从同一套场景与地形构建。网页版有独立触控界面和画质设置；它不是 Android 安装包或 iOS 应用。

## 推荐走法

| 起点 | 从这里走 | 桌面端命令 |
|---|---|---|
| 渡口 | 登岸进村，穿过低巷与第五排住宅，上坡至加藤家门外 | `bash run-summer-pockets.sh` |
| 加藤家 | 进院可从木廊望向草坪，再去土藏；不进院则沿横巷绕过北弯 | `bash visit-hillside.sh ridgegate` |
| 港后坡村 | 过两户小庭口，走过山肩上的缓街，再沿两侧有住户的坡巷回村 | `bash run-summer-pockets.sh -- --harbor=portterrace` |
| 西村诊所 | 丁字口向南，右转过前院。穿白双门，沿木廊右转进病房 | `bash run-summer-pockets.sh -- --harbor=clinic` |
| 北岸通学路 | 看方向指引，经过住区后上坡。到校门把手附近交互 | `bash run-cape.sh 13` |
| 林间水库 | 从保留的岬路拐入林中，登坝后往两边坝肩和溢洪道走 | `bash visit-weave.sh basinfork` |
| 洞湾 | 出洞面对海盗船，左边是石拱，右边是林崖。从沙滩经跳板上甲板，进入船长室 | `bash visit-reach.sh piratecove` |

港后新增的 14 户是住宅外景，有 7 户平屋和 7 户两层住宅。可走到门前，不代表每户都能进屋。林中水库、校内泳池、露营地浅塘彼此独立。部分空旷山间联络段收成土径；渡口不再单设通学指引，但仍可从渡口穿过村巷走到学校。

本项目是非官方 3D 环境漫游。住户分布、地形衔接与步行里程是设计取舍，不对应精确的原作坐标。没有把原作影片、音乐或游戏数据打进项目。

## 从源码运行

使用 Godot **4.4.1** 和 Bash，在仓库根目录执行：

```sh
bash run-summer-pockets.sh --check
bash run-summer-pockets.sh
```

`--check` 只检查启动依赖。首次正常启动会导入模型，请等导入窗口关闭，随后进入漫游。若使用其他安装位置，可设置 `GODOT_BIN` 指向 Godot 可执行文件。也可在 Godot 中导入根目录的 `project.godot` 并按 F5。

移动网页使用 WebGL 2，首次加载约 159 MiB，建议使用 Wi-Fi。在手机左侧推摇杆行走，在右侧拖动转视角。用地图选 29 个起点之一，或从渡口步行出发。手机的内存和浏览器渲染性能会影响载入与帧率。

### 构建网页

安装匹配版本的 Godot Web 导出模板，按 [web/README.md](../web/README.md) 准备依赖。从根目录执行：

```sh
GODOT_BIN=godot bash web/build.sh
python3 web/verify_package.py exports/pages.zip exports/engine/export
godot --headless --path exports/engine/stage --fixed-fps 60 --script "$PWD/web/check_anchors.gd"
python3 -m http.server 8080 --bind 127.0.0.1 --directory exports/pages
```

首次用 4.4.1 的无头导入器创建 GLB 编辑器缩略图时，可能会看到来自 dummy renderer 的 `texture_2d_get` 提示。此提示不能用来判断资源是否完整；仍要确认导出程序、包校验、落点检查和实际场景都能正常运行。

本机打开 [http://127.0.0.1:8080/](http://127.0.0.1:8080/)。不要直接双击 HTML。导出目录和缓存不进 Git。运行或导出不需要重新生成 GLB。

### 原生场景回归

先让上述桌面启动流程完成资源导入并退出，再从根目录逐项运行。把 `godot` 换成实际的 4.4.1 命令。检查脚本退出码和结果行，不能只看是否打开了场景。

```sh
check_route() {
  godot --headless --audio-driver Dummy --path . --fixed-fps 60 --script "$@"
}

# 北岸指引几何，以及独立水库落脚点（不是全村通行测试）
check_route res://tests/verify_school_wayfinding.gd
check_route res://tests/verify_front_landings.gd -- --reservoir-only

# 加藤家、诊所和新坡村。最后一项从宅门出发，正反向检查全部 14 户门前
check_route "$PWD/proof/weave/05-checks/house_walk.gd"
check_route "$PWD/proof/weave/07-checks/clinic_checks.gd" -- --harbor=clinic
check_route "$PWD/proof/weave/10-checks/terrace_walk.gd" -- --harbor=ridgegate --homes

# 从洞湾走上甲板，绕船长室的桌子回到沙滩。步行和跑步使用各自的转折点
S="$PWD/proof/weave/03-checks"
SHIP_ROUTE="$S/shortship-walk.json" check_route "$S/shore_walk.gd" -- --harbor=piratecove --walk=shortship
SHIP_ROUTE="$S/shortship-v2.json" check_route "$S/shore_walk.gd" -- --harbor=piratecove --walk=shortship --sprint
```

坡村脚本不带用户参数时从渡口跑闭环；从 `ridgegate` 开始时还可把 `--homes` 换成 `--edge` 检查巷边。加 `--sprint` 切换到跑步。原生脚本检验路线和落点，不能代替移动浏览器手势、WebGL 兼容性或真机帧率测试。

### 工程边界

- `assets/`、`lighting/`、`scenes/` 和 `scripts/` 提供可导入的资产与运行时代码。桌面版延用原有用户数据目录。
- `tests/` 及 `proof/weave/` 中的脚本用于分段验证。历史脚本可能针对早期地形；请优先使用本页列出的入口。
- `tools/` 中保留了建模与地形工具。部分工具以相应阶段的旧模型、地形或校验值为输入，不能直接在 v0.3 终态上反复叠加。历史备份不属于安装依赖。
