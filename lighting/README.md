# P0 · 向海的盛夏日光

把 `summer_daylight.tscn` 实例化一次，保持世界原点。它包括海拔 Y=0 的海面、暖色东南太阳、冷色环境光与蓝色空气透视；场景中不必再放第二组太阳、环境或海面。

- `painted_day_sky.png` 是脚本绘制的原创球形 2048×1024 背景。积云主体由可编辑的椭圆体轮廓与多尺度噪声组成，云底用冷色分层，不是原作图片或第三方天空盒。
- `coastal_distance.png` 根据本项目岛屿海岸曲线生成。贴图按 XZ 世界坐标计算到岸距离，近岸浅青绿、离岸深蓝，远处减弱反光和波纹。使用单张平面和一个距离纹理采样，不读取屏幕深度，不依赖透明混合和反射缓冲。若更改海岸线，请同步 `build_maps.py` 的海岸控制点后重新生成。它表现海面视觉渐变，不是碰撞或水深判定。
- `build_maps.py` 需要 Python 3、NumPy、Pillow；Godot 运行不依赖 Python。离线再生：`python3 lighting/build_maps.py`。当前山谷版执行 `python3 lighting/build_maps.py --coast-only`，读取 `assets/village/terrain_contract.json`，更新整圈海岸距离。
- P0 当前只有盛夏白天。视觉参照是[第 1 话公开场景图](https://summerpockets-anime.jp/wp_summer/wp-content/themes/summerpocket_thema/img/story/01/03.jpg)的树荫、远岛与海面关系，以及[Key 游戏官网画面](https://key.visualarts.gr.jp/summer_rb/common/image/sprb_story_img_2.png)的白云高光与海天颜色；没有引入上述图像数据。日后再做黄昏/夜景，不以调整色温冒充完整预设。

验收执行：
```sh
godot --headless --path . --editor --import
godot --path . --rendering-method gl_compatibility
```

实际部件测试：Godot 4.8 的 OpenGL 4.5 Compatibility（Mesa llvmpipe）真实绘制了海平面与天空，两份着色器没有报错。这个结论不是目标独显性能数据，也不代替整岛实际走路与截图验收。
