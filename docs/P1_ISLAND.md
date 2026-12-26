# 鸟白岛 · 全岛山形预览

从渡口看过去，先是码头与台阶，然后是坡上的屋檐，最后才是偏向一边的树冠和山脊。从空中看同一条路，能看见山脚在哪里让给聚落，哪里又沿水库收窄。这个版本先让你判断这两种视角是否讲得通，不是原作的精确地图。

![Godot 实机全岛视角](../proof/island/island.png)

## 同一座岛，三种看法

打开解压得到的 `IslandPreview` 文件夹。在 Linux 桌面使用 Godot 4.4.1：

```sh
bash run-island.sh                 # 直接看整座岛
bash run-summer-pockets.sh         # 原入口，从港口步行
bash visit-mainland.sh valley      # 谷口，朝向原来断差最明显的林坡
```

- **V**：用玩家自己的镜头飞到全岛视角；再按一次重新取景。与 **M** 步行图同向，港湾在画面左侧、学校在中间靠上、狭长岬角朝右。俯瞰图有透视，轮廓不与平面图逐像素重合。
- **鼠标**转向，**WASD** 飞行，**Shift** 加速，**空格 / Ctrl** 升降。在高处推进快，接近树梢时恢复普通速度与视角。**H** 隐藏或显示操作栏；**Esc** 释放鼠标，单击场景重新控制。
- **F** 回到步行。高空或水面上方会返回起飞前的安全位置；贴近可落脚地面时，可就地落下。**M** 打开或收起原来的步行图，飞出图框时不再显示误导性的定位针。若 M 已打开，请先合上再按 V。
- 想在同一地面点对照山形，先停下看清屋顶，按 **V**，不移动再按 **F**。位置和看向会一同恢复。原来单按 F 进入近地飞行的方式不变。

![同一启动过程从全岛返回港口](../proof/island/quay.png)

## 推荐沿途停下来的四处

这些入口只把人放到原场景的路上，不另载小地图。

| 命令 | 观察点 |
| --- | --- |
| `bash visit-mainland.sh office` | 镇公所附近。看路边是怎样从屋顶逐渐过渡到林坡。 |
| `bash visit-mainland.sh valley` | 谷口。看房子后方原来接近竖直的地形，沿路往前走到山脚。 |
| `bash visit-mainland.sh village` | 林间岔路的高处。沿坡回望低处的房屋，绕回主路。 |
| `bash visit-mainland.sh bank` | 水库堤岸。顺救生圈一侧的栏杆往前走，看山林在水边收坡。 |

若想亲自爬上山，仍可运行 `bash run-mountain.sh`。从登山口沿原山径经过两个回头弯，走上约 46 米高的山顶。老的短桥、海滩和住宅入口也保留了，详见 `bash visit-mainland.sh --help`。

## 这次换了什么

- 调整了主岛的真实地表高度、法线、顶点着色和同源碰撞面，不是在天际线贴一张山景画。主岛轮廓、岛外水域的位置、三处内水、铺装路面、港口、船、学校、鸣濑家、短桥和原登山径不挪位。
- 在谷口的 46 个剖面上，每隔 2 米取一个点，比较相邻两行地面（X 从 −140 到 −50，Z 88 到 90）。原来有 45 处在横向 2 米内高差超过 8 米，现在是 0 处。**这是路旁山坡，不是公路纵坡。** 山顶侧壁和部分既有岩面仍然很陡。
- 在现有树群中重定 2,826 个树木锚点，保留原有 723 块岩石不动。另加 82 株小乔木、420 组矮丛及 180 处坡脚植被。谷口局部补上土石、苔色和根部阴影。高空远眺时提高细路面显示精度，海面改用较大的色块和碎光；回到低处恢复原镜头。
- 尚未把镇公所到谷口的百米街道整体垫高。把现有街道直接抬成试拟断面，会在谷口造成约 4.7 米填高，必须连同挡墙、宅门与支路衔接分开验证。此版保留原有可走路面，先看岛形和村落比例。

## 对照与边界

参考的是村落和山体的空间关系：游戏片头 OP00 约 01:52 的低码头、屋檐和后山，OP01 约 00:27 的长水面和林脊；动画第 1 集约 03:28–03:50 的上下两条路，第 3 集约 16:22 从坡边回望聚落。版本和片头长度可能造成秒数差异。没有移用动画画面、游戏素材或代码。

按本工程的水平投影估计，主岛扣掉内水约 25.45 公顷。草案把约六成留给山林，约四成给村落、道路、田地等；**这只是设计比例**。按海拔计，6 米以上的面积占比约由 34% 变为 48%，10 米以上约由 22% 变为 31%，山顶仍约 46 米。不能用这些海拔占比冒充原作面积或山林覆盖率。

## 验证与制作入口

```sh
bash run-summer-pockets.sh --check
bash run-island.sh --check
for p in office valley village bank; do bash visit-mainland.sh "$p" --check || break; done
```

第一条检查缓存。第二条验证实景取景、岸线、飞行、重置、返回和步行。第三条逐个加载路面起点，确认行进中双脚持续落地。若要用图形窗口复拍上面的两张图，在项目目录中指定全新的输出目录：

```sh
out="$(mktemp -d)"
bash run-summer-pockets.sh --engine-args --disable-render-loop --resolution 1600x900 --rendering-method gl_compatibility --audio-driver Dummy --fixed-fps 60 --script res://tests/verify_island_overview.gd -- --whole-island --shots="$out"
printf '%s\n' "$out"
```

运行不需要 Python。若从上一版 MountainWalk 重建本次地表，另需 Python 3、NumPy 和 SciPy。上一版项目必须保持不变并已完成 Godot 4.4.1 导入。把 `OLD` 改成上一版项目的绝对路径，`NEW` 指向本版项目目录。使用独立输出目录：

```sh
OLD="/path/to/MountainWalk/IslandPreview"
NEW="$PWD"
OUT="$(mktemp -d)"
python3 -B "$NEW/tools/build_island_mass.py" "$OLD" "$OUT"
godot --headless --path "$OLD" --script "$NEW/tools/survey_foothills.gd" -- "$OUT/contacts.json"
python3 -B "$NEW/tools/build_foothills.py" "$OLD" "$OUT" "$OUT/contacts.json" "$OUT"
sha256sum "$OUT"/assets/village/{ground.glb,groves.json,foothills.json}
```

重建的三个文件须成套使用；仅生成它们不会替换任何项目。旧版 Blender 工程是原始基础，不含这次对地表的后处理。不要只导回旧地面，或把旧缓存套到新地面上。
