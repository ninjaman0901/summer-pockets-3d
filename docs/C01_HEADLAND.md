# C01 · 港道海岬

沿候船亭内侧石阶登上环路，接港道（HarborRoad），在弯道的风形松下离开灰水泥步道。碎贝小径经过海滨雏菊和木椅，沿着双绳护栏外端转向下坡，从花岗岩间看海。回身能望见港湾。这里是可徒步往返的海岬，不是灯塔支路，也没有角色、剧情、传送、坐下或采集交互。

**位置（Godot 米）**：港道弯口 `(103.58, 2.64, 52.50)` → 草地 `(118, 2.60, 53)` → 绳栏开口 `(125.85, 2.60, 58.50)` → 岸石之间 `(131.65, ~1.20, 57.70)`。椅子在 `(120.69, 2.60, 49.52)`，与路面不重叠。位置是本工程的漫游安排，不代表官方坐标。

## 模型与检查

- 可编辑工程：`source_blender/village/C01_Headland.blend`。运行版本：`assets/village/C01_Headland.glb`。树干、石块、长椅和护栏拥有碰撞，植被与薄层小径不会挡路。小径高度依据 `ground.glb` 的碰撞三角形插值，不另做悬空平台。
- `scripts/headland_finish.gd` 只为海岬的树冠、岩石、步道、海草和花安装材质。Blender 显示底色，风和笔触需要在 Godot 中查看。
- 验证启动场景、步行及往返（图形拍摄需要正常显示环境）：

```sh
godot --headless --path . --import
godot --headless --fixed-fps 60 --path . --script res://tests/verify_headland.gd
godot --audio-driver Dummy --path . --resolution 1280x720 --script res://tests/capture_headland.gd -- "$PWD/proof/cape" road_bend return outlook tide
```

行走测试从正常出生点出发，在草地段验证中线及左右 1.25 米、收窄至岩缝的去路和回程，再检查长椅附近与返港。截图单独使用固定机位，未改变正常游戏相机。若重建地形影响这里，可从项目根目录运行 `blender -b --python-exit-code 1 -P tools/build_headland.py` 重新贴地；会覆写上述两份模型，请先保存手工修改。

## 美术参考

[动画官方故事剧照](https://summerpockets-anime.jp/)（第 1、3 话的滨海光色与绿荫）、[玩家对照文章第 8 节](https://note.com/petal_of_lily/n/nc7fd7c57655b)（浅色海岸、低柱绳栏和缝边杂草）。本处松树轮廓、木椅、石群和路线为原创，不含原作图片、角色或模型。
