# 复核方法

在工程根目录（有 `project.godot` 的那一层）操作。建议先退出当前试玩，避免同时启动多个场景。

```sh
bash run-cape.sh --check
bash run-cape.sh 17 --check-start
sha256sum -c --quiet proof/island-details/qa/scene3.sha256
```

- **走测**：`summary.tsv` 每行是一组，第二列为退出码，第四列为末条摘要；同名 `.log` 是原始结果。29 组使用相同的 222 个运行和测试文件、Godot 4.4.1、无画面模式。`controls.log` 只覆盖可在无画面环境重现的按键行为。`ring.log` 的里程包含顺行、逆行和支路，不是环岛一圈的长度。
- **额外复核**：`span.log` 是本机真角色从 16 号入口穿前后桥，再上屋顶沿两侧走、进阁楼、原路下来的测试。`physical.log` 为本机复跑的小卖铺路线；`route.log` 是同一条来路中途停下转头的取景测试，仅该取景脚本使用控制器的无焦点分支，不改发行版。`before/blocked.log` 记录旧柱挡住冰柜来路的失败，和最终测试分开存放。
- **实机画面**：`review.log` 为 40 个独立入口，`open.log` 是另 2 个空泊视角，`19.log` 用正式入口和真实 E 推窗。`photoschool.log` 是额外 19 个贴地取景，其中 O0–O4 是同窗转头，诊断取景可直接驱动窗扇，不用来证明按键有效；按键往返另见 `attic.log`。`shops.log` 为 9 个商店方向及地图。画面和走测有重复，不能相加当成不同地点。截图里的 A、B 标号是取景提示，非原作截图。
- **还原界限**：屏幕图只对应到这版看得见的空间关系，不能从步行通过推出画风、焦距、坡度或世界坐标与原作一致。
- **导入提示**：Godot 无画面编辑器重新导入两个 GLB 时，预览纹理可能出现 `texture_2d_get: Parameter "t" is null`。这是离线导入日志，不是起点检查结果。已附生成的游戏缓存，`--check` 会报告是否可直接运行。

只复查最容易卡住的两条路：

```sh
bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script res://tests/verify_shop_walk.gd -- --harbor=shopwalk
bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script "$PWD/proof/island-details/qa/verify_detail_span.gd" -- --harbor=poolside
```

复查全部可运行 `bash proof/island-details/qa/recheck.sh`，会串行打开多次无画面场景。重建工具在 `tools/build_island_detail.py`，几何检查只读：`python3 -B tools/check_island_detail.py "$HOME/Downloads/Summer-Pockets-3D-P1-SchoolPoolGrade-Preview"`。需要 Python 与 NumPy。
