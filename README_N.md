# 南岬林地与洞湾 · N 版独立试玩

当前目录执行 `bash visit-reach.sh`，从公用山路的半山岔口开始；或照旧用 `bash run-summer-pockets.sh` 从渡口开始。原 M 版的 `bash visit-ao.sh` 也可用。所有入口在同一场景，不需中途传送。

- 末户 `bash visit-reach.sh lasthouse` → 半山岔口 → 岬地林坡 → 橙色凸面镜 → 小库、旧轨 → 帐篷和洞口 → 海湾、船长室。
- 林间空地 `bash visit-reach.sh woodbowl`；营地 `bash visit-reach.sh tentturn`；林塘 `bash visit-reach.sh forestpool`。
- [九页游览、实走轨迹与前后对照](proof/reach/N版_南岬林地与洞湾.pdf)。从同一户门前到洞口的水平位移累加约从 361 变为 739 米。新岬地仍接在主岛，不另架直通海堤。城镇和原有半山岔口不动。旧轨、营地、洞、船整体向外移动，铁轨和洞的距离没有相应加长。
- 第 5 集的浅塘与双帐有剪接。水面在帐侧灌丛后是设计选择，不代表片中距离。深色野猪为静态环境模型。没有按“三天”硬算路程，不添加角色、剧情或音轨。
- `proof/reach/logs` 保存本版实走记录；`proof/reach/measure` 中的轨迹分析另含三维距离，不能和图册水平里程混用；`proof/reach/lab` 用于标记修正前的调试记录，不是最终验收。旧版对照记录对应各自版本。
- 生成资产：用 `tools/reach/SourceN/复建说明.md` 从未经修改的 M 重新生成空目录增量，再执行 `python3 -B tools/reach/apply_finish.py /新目录/增量`。这一步补齐树冠、林径材质、水面视距、地图轮廓和两个重定位的可选出生点。只针对新生成的增量；不要在旧版工程上执行。运行试玩不需要生成脚本。
- 复验命令见 `tools/reach/runqa.sh` 和 `finish.sh`。需本机 Godot 4.4.1 和 Linux；本版没有联网、提交或部署。
