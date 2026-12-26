# 鸟白岛 P0 · 港口中央入口修订

## 参考与创作范围

- [TV 动画官网第 2 话场景图](https://summerpockets-anime.jp/wp_summer/wp-content/themes/summerpocket_thema/img/story/02/02.jpg)：淡色混凝土平台、低矮边缘、低系缆块和红白渡船。**参考画面，不是官方平面图**。
- [第 1 话抵港镜头的转载](https://summer-pockets.main.jp/wp-content/uploads/2025/04/a003.jpg)与[原版游戏港口背景转载](https://summer-pockets.main.jp/wp-content/uploads/2024/07/minato-2.jpg)：大型白舱红船身、双柱横梁、开阔素混凝土、局部护栏和上船开口。游戏镜头还可见横向遮棚投影。这两张用于视觉核对，不随工程分发。
- [Key 的 REFLECTION BLUE 官方故事页](https://key.visualarts.gr.jp/summer_rb/story.html)明确角色乘定期联络船来岛。地区限制使当前云端无法播放合法发行商的第 1 话全片；仅按经过核对的画面说能确认的建筑元素。
- 从渡口正中心上岸走向连续的上山台阶，是本轮玩家指定的可走设计，不声称原片已经证实完整动线。模型、纹理和护栏布局均重新制作，不包含动画原图或游戏资源。

## 实装边界

原先小码头的窄护栏槽与侧绕路被替换。新中央通道为世界 X=18 米：延伸泊位 → 平坦港前场 → 三段可见踏步与平台 → 回接原路线。旧绝对坐标 X=26 在此前方部分已经是海，X=18 持续接陆。泊位侧面有可通行登船桥；停泊船为静态场景，未加入航行操作。石阶视觉保留独立台阶，底层连续碰撞面避免第一人称在竖直踏面卡住。加藤家、灯塔、主走路/飞行控制和项目启动配置不重做。

## 启动与实拍

在工程根目录用 Godot 4.4.1 或兼容版本：

```sh
godot --headless --path . --import
godot --path .
```

默认出生在新泊位，朝陆向前走就会进入台阶。右手侧看护栏开口及登船坡桥，能走到停泊船下层甲板；上到台地后接回原来的加藤家与灯塔路线。

```sh
godot --path . --resolution 1280x720 --audio-driver Dummy -- --port-only --capture="$PWD/port2-captures"
```

这五张由同一游戏场景的真实 3D 相机捕获；需要有图形显示的 Godot。机位：实际出生位朝向；泊位看内陆；台阶上往海；港角看渡船；近处看登船桥。

## 独立验收命令

```sh
godot --headless --fixed-fps 60 --path . --script res://tests/verify_port_axial_walk.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_island_walk.gd
godot --headless --fixed-fps 60 --path . --script res://tests/verify_player_fixture.gd
godot --headless --path . --script res://tests/verify_port_terrain.gd
```

轴向测试从正常入口触发真实 W/S，量测约 4.15 米台阶爬升，回到同一条线。登船测试用 A/D 通过真实栏杆开口跨坡桥再返回。另检验船底与伸入海中的泊位两侧有实际水深，非陆地上的假延伸。Godot 4.4.1 用于交互回归，实际截图由 Godot 4.8 Compatibility／Mesa 软件渲染生成。软件渲染不代表本机性能；没有重新测网页或移动端。
