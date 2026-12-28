# 港口到加藤家 · 街角细化版（KatoLane）

[查看本次与上一试玩版的五个同机位对照](proof/kato-slope/detail.jpg) · [站在门内向街对面看](proof/kato-slope/after/gateinside.png)

**从码头按平时的方式出发。** 不需要读档、飞行或传送。上了原有石阶，朝左沿港边走十几米，见到“坂道・加藤家”的小木牌再右转，穿过错层民居，在“海見坂”牌旁沿高处小路走，白管栏杆旁回头看港湾。往西下山，接入田舍步道后经过白鸟居的巷口；去加藤家不要钻进鸟居。下一个小木牌前走左侧的窄坡，沿石墙和民居向上，最后从两户之间转出来，过原环岛步道就是加藤家。

## 启动

在本文件夹运行 `bash run-summer-pockets.sh`。操作与原版相同：WASD 走路、Shift 跑步、M 导览、H 隐藏界面、Esc 释放鼠标。试玩使用单独的配置目录，不会把设置写回原版。

也可以选一个落脚点开始走，不必每次从码头起步：

- `bash run-summer-pockets.sh -- --harbor=portalleys`：港边坡口。
- `bash run-summer-pockets.sh -- --harbor=hillridge`：白色三管栏杆、屋瓦与港湾。
- `bash run-summer-pockets.sh -- --harbor=sidealley`：从主路看进鸟居侧巷。
- `bash run-summer-pockets.sh -- --harbor=homehill`：加藤家前上坡。
- `bash run-summer-pockets.sh -- --harbor=lastbend`：两宅之间的最后转角。
- `bash run-summer-pockets.sh -- --harbor=gateinside`：从加藤家门内隔着格扇回望邻居的木墙。
- `bash run-summer-pockets.sh -- --harbor=kato`：原有加藤家大门。

## 取舍与边界

- 基于本机 902a8fc 工作副本。原码头、渡船、上岸阶梯、学校、灯塔、山上神社、环岛步道与加藤家均沿用原位置和模型。路沿新住宅是外立面，不是新增室内；加藤家原有玄关和室内仍可进入。
- 参考的是本机挂载的第一集及之前保存的局部视角：海侧错层灰瓦、局部白管护栏，03:28 主路经过鸟居侧巷，约 03:58 至 04:01 的浅色窄坡、石基、深木檐、边沟和房屋。所有新几何、材质与行走连接自行设计，不使用动画截图作贴图，不加声音、角色或剧情。
- 片中没有一镜到底的测量证据。门外走近与门内回望是两个独立机位，之后的迷路画面也不当作回家路线的一环。码头与村坡的具体转折、田舍步道的连接、末段巷道从两家之间转出、各段距离和高差都是针对现有岛图的设计，不宣称与原作逐米一致。原先的高架式下坡横穿旧路，终点也没有接入乡间步道；现沿北侧山脚下降，顺接真实路口，保留穿行的乡间步道和谷道。
- 右边原有的村道仍可走，去住处走左边小巷更接近这次设计的视角。桌面本地版，未推送或部署。从门内回望时，对门新增的石脚木板墙、窄格窗和短白网栏分置在巷口两侧，仍能看到原有邻宅。没有为了对齐单一视角把路封住。

## 比较与验证

同机位对比在 [proof/kato-slope](proof/kato-slope/README.md)。所有截图只展示用户项目中的场景，固定相同 XZ、世界朝向和 65° 垂直视野，镜头高度分别取当版实际地面以上 1.65 米。地形改变处绝对 Y 随地面走。图片用于看构图，不代替真实输入试走。

```bash
bash run-summer-pockets.sh --check
bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script res://tests/verify_kato_walk.gd
bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script res://tests/verify_kato_walk.gd -- --sprint
bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script res://tests/verify_kato_walk.gd -- --lower
bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script res://tests/verify_kato_links.gd
bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --script res://tests/verify_kato_corner.gd
```

开发复现：模型生成器是 `tools/build_port_hillside_alleys.py`，输入为另一个未改过的 902a8fc 工程目录（作为唯一参数），输出写到生成器所在工程。先校验输入哈希，拒绝用本工程作为源。需要 Python 与 NumPy。静态检查脚本 `tools/verify_kato_mesh.py` 取相同参数。单独的入口检查会把角色放在测试起点；只有 `verify_kato_walk.gd` 记录从真实出生点出发、不瞬移的整段往返。
