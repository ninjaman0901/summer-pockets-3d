# 夏日岛屿漫游 · P0 艺术参考与实机验收

这是无剧情的原创 3D 环境切片。借鉴《Summer Pockets／夏日口袋》的夏日海岛氛围，不用官方截图、模型、贴图、声音、角色、标志或代码作为项目资产。下列链接只供制作和评审，不打进游戏。地名与动线用于 P0 制作，不是原作地理复原。

## 参考证据：看到了什么，没有看到什么

| 来源 | 已核实的证据 | 不从参考推断 |
| --- | --- | --- |
| [Key 主创 魁开发日记](https://key.visualarts.gr.jp/diary/2018/08/post_174.html) | 动画前的游戏开发记录；鸟白岛设定约八成来自直岛、男木岛、女木岛的组合 | 不直接套用任一实岛的街图，也不宣称任何地形比例为官方尺寸 |
| [Key 官方故事](https://key.visualarts.gr.jp/summer_rb/story.html) · [官方场景图直链](https://key.visualarts.gr.jp/summer_rb/common/image/sprb_story_img_1.jpg) | 官方叙事先坐船再到岛上亲属家；已目视场景图的深蓝海、远岛蓝灰分层和明亮白云 | 不宣称有可测量的渡口至灯塔导航图 |
| [TV 动画第 1 话场景图 02](https://summerpockets-anime.jp/wp_summer/wp-content/themes/summerpocket_thema/img/story/01/02.jpg) · [场景图 03](https://summerpockets-anime.jp/wp_summer/wp-content/themes/summerpocket_thema/img/story/01/03.jpg) · [第 8 话场景图 03](https://summerpockets-anime.jp/wp_summer/wp-content/themes/summerpocket_thema/img/story/08/03.jpg) | 已目视：瓦顶沿坡叠落、木墙、石砌挡墙、电线、大块白色积云、暗檐框住明亮庭院 | 这些是官方发布的画面，不当作完整动画逐镜校对；现实中的石井商店是否是原作加藤宅未经证实 |
| [动画官网公布的高松参考导览](https://summerpockets-anime.jp/news/23/) · [导览照片](https://jp.pokke.in/takamatsu_guide/) | 已目视男木岛海边道路的水泥矮墙，陆侧石砌与灌木、村路、渔协门前与灯塔实景 | 现实照片不是项目贴图，也不照搬标牌 |
| [TV 动画第 7 话场景图 05](https://summerpockets-anime.jp/wp_summer/wp-content/themes/summerpocket_thema/img/story/07/05.jpg) · [高松市灯塔文保资料](https://www.city.takamatsu.kagawa.jp/kurashi/kosodate/bunka/bunkazai/shiteibunkazai/kenzo/ogishima_todai.html) | 目视细图，结合市方资料：浅灰花岗石、近看可读砌缝、灯室外金属围台、一侧低附屋 | 不照描实景轮廓或复用其图像；塔体不是高亮纯白塑料柱 |

## P0 材质与构图验收基线

- **A01 渡口、防波堤。** 浅灰水泥面、深灰受潮底带、局部石块或护坡，金属锈色只在五金处出现，绳桩、救生圈与渔具不堵路。岸水应比深水更蓝绿；浪线沿接触带，不能冒在陆地中。低矮渔港，以海平线和远岛展开纵深。港区的小设施不能抢掉海天。
- **A02 旧宅、坡巷和庭院。** 木格栅与深檐用静暗木色，瓦顶用不太饱和的深蓝灰；院墙为暖灰石、地面为少量砂土与野草。正午先验收檐下的阴影轮廓与院中直射对比，避免给所有表面套同色、同反光度；巷道上视能读出前中后几层，不靠一排同款屋。
- **A03 沿海坡路。** 稍亮的旧水泥/细颗粒路面，海侧断续矮墙、陆侧真实抬高的石砌护坡与绿植；道路弧度先露海，再折返上坡，别用一条可望到底的直线。用远近分层验证地平线、岸水与山坡而不是满镜头浓雾。路面和台阶交接无裂缝、无重合闪烁。
- **A04 灯塔岬角。** 塔身浅灰、低反光、少量有规律的灰白砌缝；栏杆与灯室用不同材质，灯窗不能与塔壁同一亮度。浅灰岩石、风吹草丛、若干低矮设施，不要造为同尺寸方块或看不出落差的大平板。灯塔在玩家到达前读得出剪影。
- **照明。** 全线默认明亮夏日；朝阳面偏暖但不通橙，阴影浅灰蓝并保留细节；夕照不压黑地表；夜色星蓝且仅实际灯具发光。天空、云、远岛、海水组成背景，避免高饱和统一蓝色或灰雾抹平。若本轮只有正午模式，要写作 P0 正午已验证，其余时间段未验证。

## 证据分级

1. **游戏内实拍**：Godot 通过真实图形驱动渲染场景，截图记录引擎版本、驱动、分辨率、时间段、镜头位置。若是软件光栅请注明。在固定机位外，至少实际从 A01 走到 A04 一次；在旧宅上坡、靠海矮墙和灯塔入口各验碰撞或狭口通行。
2. **自动测试**：可复查操作和碰撞日志、路径连续性采样、各脚本与资源导入。无屏 `--headless` 是逻辑校验，不是画质或图形实拍。
3. **外部预览**：若游戏图形环境不可用，Blender 离线渲染可核对模型体块、海天相对色、构图，但须清楚标为美术预览，不能当游戏截图。无实拍时，不将画质门控或移动端性能记为通过。

## 实装资产记录（读取 GLB，而非仅按目标清单推测）

| 区域、运行 GLB（`assets/`）与 Blender 编辑源（`source_blender/`） | 材质实现 |
| --- | --- |
| A01 `landmarks/port.glb` / `port.blend` | 水泥 ChannelConcrete、湿玄武岩 BasaltWet、镀锌管与深色五金 Galvanized / Gunmetal、橡胶 Rubber、琥珀防撞块 FenderAmber、旧木 CedarMellow。主材大多不含金属，粗糙度 .77；金属件约 .24 / .42（金属度 / 粗糙度）。 |
| A02 `landmarks/kato_house.glb` / `kato_house.blend` | 暗檐 InkTimber、杉木 CedarEnd / CedarMellow、灰蓝瓦 KawaraDark / Mid / Light、暖灰石 SillStone、暖抹灰 WarmPlaster、蓝靛门帘 NorenIndigo 和象牙纸 PaperIvory。深窗色 DeepGlass 粗糙度 .24；它不是可穿透的透明天空。 |
| A03 `terrain/island_blockout.glb` / `island_blockout.blend` | 岛地与道路共享一组由顶点色定义的海岸/岩石/草地调色，材质不含金属、粗糙度 .95；路面与岛地为独立网格。岸边水面另外由 Godot 海水空间着色器绘制，使用原生生成的海岸距离图和色带。 |
| A04 `landmarks/lighthouse.glb` / `lighthouse.blend` | 塔身为花岗石色组 GranitePale / Warm / Cool、GraniteJoint 暗砌缝配浅棱 GraniteEdge；附屋使用 FreshLime、Timber 和 Kawara 组。灯室使用 DeepGlass / GlazedTeal 材料，铁围栏独立上色；无官方光照图。 |

本轮核对以上四个 GLB 均不含图片引用或外部 URI；正式展示中的天空和海岸距离图位于 `lighting/`，由项目工具独立生成。非角色原创场景是交付内容，原作链接是参考来源，不随游戏导入。此段的材质审核不限于可见截图；碰撞代理在模型中的可识别材质并非预期可见外观。

## 实证与范围

- Godot 4.4.1 对可运行切片完成导入；独立角色夹具通过 18/18，正式入口的角色往返港口至灯塔通过 37/37。后者使用实际动作输入和碰撞更新，记录 6050 个物理步、最长连续离地 0 步、最大单步位移约 5.5 cm。机位与步行报告含义仍分开。
- Godot 4.8 Compatibility 在云端 Mesa llvmpipe 软件图形驱动中采图；三维材质、阴影、海和天空是项目渲染，不是 Blender 独立资产预览或概念图。可按《镜头与回归检查》重新取样。软件耗时不计入用户机器性能。
- 本轮验证的是 135.18 米港口到灯塔路径与四个区段，不是规划中的约 600–900 米完整岛屿、室内、昼夜循环或目标机器的 1080p 60 FPS。
