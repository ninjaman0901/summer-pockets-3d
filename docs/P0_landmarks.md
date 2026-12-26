# P0 地标模型与接入说明

本次是原创几何和原创配色。无截图贴片、提取纹理、原游戏音乐或第三方模型。现阶段不上室内：住宅和灯塔的门是外观，不是可进入房间。道路、远景、水体、灯光与玩家系统由主场景管理。

| 地标 | GLB / 可编辑源 | Godot 安装原点 (X,Y,Z) | 可见模型 / 碰撞体 |
|---|---|---|---|
| A01 登岛码头 | assets/landmarks/port.glb / port.blend | (26, 2, 67) | 13 / 19 |
| A02 加藤家风格庭院 | assets/landmarks/kato_house.glb / kato_house.blend | (-16, 7.6, 20) | 14 / 14 |
| A04 海岬灯塔及看守所 | assets/landmarks/lighthouse.glb / lighthouse.blend | (29, 16.5, -54) | 24 / 6 |

- A01 核心：间断避浪构件、带航标的可步行防波段、具实心挡护的栏杆、工作棚和原创小渔船；船只在栏杆外作景，不是捷径。防波段入口世界 X26.55–30.55、Z71.8；需要周围地形承托码头后方广场。
- A02 核心：独立瓦列、木柱、墙面木板、滑窗和檐廊。庭院东南侧开放；南侧台阶两级，庭院踏石是低矮装饰，不应作为台阶碰撞。
- A04 核心：约 14.45 m 至顶尖，石灰色庵治石式砌块筒身、白色环廊、带竖格的罩顶和矩形附屋。现实标志性形体有出处；后部、附屋尺寸、道路朝向、门窗及室外家具不是实测复原。
- `-colonly` 代理是独立简化网格，Godot 正常导入把它们转换为 StaticBody3D，保留视觉体数如上。三套模型共 113,606 个可见三角形（5,328 / 52,458 / 55,820）。无外部图片依赖。GLB 为米制；Blender Z 向上、-Y 为南，导出成 Godot Y 向上、+Z 为南。

## 参考与范围

- [官方动漫第 1 话港口参考帧](https://summerpockets-anime.jp/wp_summer/wp-content/themes/summerpocket_thema/img/story/01/06.jpg)：确认低矮结构、岛间蓝水、电线杆等观察要素；未引用图像数据。
- [Key 原作场景记](https://key.visualarts.gr.jp/diary/2018/08/post_174.html)与[高松市官方特集](https://www.art-takamatsu.com/summerpockets/)：确认岛上见到多种实地取材；住宅未获完整后部或测绘资料。
- [日本文化厅男木岛灯塔条目](https://www.bunka.go.jp/kindai/todai/041/index.html)：来源明确的未涂白石筒、白色环廊和邻设附屋；比例做了可玩场景化处理。
- [Key 二创指引](https://key.visualarts.gr.jp/guideline)并不替代动画权利授权；公开分发前保留原创资产溯源，不声称官方授权或复刻官方游戏。

## 验证与重建

```sh
godot --headless --path . --editor --import
godot --headless --path . --script res://tests/test_landmarks_import.gd
blender -b --python-exit-code 1 -t 3 -P tools/build_landmarks.py -- --preview-only
# 真正重建 GLB 和 .blend 才用：
blender -b --python-exit-code 1 -t 3 -P tools/build_landmarks.py --
```

Godot 4.8 的独立空项目实测三套 GLB 和全部 39 个代理可实例化。Blender 4.3.2 的独立建模渲染在 `proof/landmark_port.png`、`proof/landmark_kato_house.png`、`proof/landmark_lighthouse.png`。此图用于观看模型和朝向，不等于主场景截图或走图验收。
