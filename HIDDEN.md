# H｜山脚民居、隐径和主岛海岸

独立 Linux 试玩，不覆盖 G。默认还是从码头起步。先看 [10 页实机对比](proof/hidden/山脚民居与隐径_H版实机对照.pdf)，再对照 [校下 46 户和对岸 3 户的入口图](proof/hidden/鸟白岛-H版住宅与步行路网.png)。

```bash
bash ~/Downloads/Summer-Pockets-3D-P1-HiddenPass-Preview/run-summer-pockets.sh
bash ~/Downloads/Summer-Pockets-3D-P1-HiddenPass-Preview/run-summer-pockets.sh -- --harbor=coastturn
```

## 从哪儿看

- 沿用移动、鼠标转向、Shift 跑步、M 看地图。要换起点，把第二行末尾的 coastturn 换成下列英文名。
- pooldescent：泳池下方，沿坡下行看屋脚，再从田边回望。下方 14 户、巷西 21 户、东 11 户，湾对面另有 3 户。房屋入口测试不等于所有房间都可进入。
- shopdoor：小卖铺。先沿现有居民路走，公用步道旁才分出通向旧轨的岔路。只想看发现过程可选 kamometrail、railmirror 或 railyard。首段约 61 米是岩土路，不再从入口就铺铁轨。
- railportal：营地、洞口、干侧石径、海湾、跳板、船长室。rill：营地水边。第 5、6 集可见的旧轨、洞口、帐篷和水光仅作为关系参考，支路位置、洞型、水系和抵达里程是本地设计，未把某一座鸟居硬认作入口。
- coastturn：主岛海堤转上自然土坡，经山路、公用林道和果园回海岸。撤去临洞一段约 270 米的重复堤路和六根电杆，改走约 364 米，其中约 76 米为新上坡，其余复用已有步道。没有另开通向海盗船的后门。整圈有离开水线的路段，并非环崖一圈悬挑硬路。

## 已做和仍有差距

- 校下 30 段入户足痕和短接，另补对岸 3 段。屋缘与坡面相交的检验、树木和枝叶复核见 proof/hidden/settlement。石脚局部仍可见；Sc00 台阶旁和东排田地上沿仍有陡坎，下一步应放坡而不是拿树遮住。
- 小卖铺 → 旧轨 → 洞口走东西两侧，共约 1.72 公里；四条林间回游、船长室来回、灯塔、校门、泳池、水坝、沿街 25 户和海堤正反向均另行实测。脚步记录使用正常玩家碰撞和地形，不用空中镜头代替验收。
- 隐径目前是发现式的自由通行，没有剧情挖掘。洞中实机较暗。西岸退路对照使用 G 版固定机位，H 在同一坐标已没有实体堤路。
- H 沿用 E 的加藤家外观和 G 的鸣濑院落，未重做加藤家室内尺度与实心侧翼。岛界和聚落进一步扩展单独在下一版进行。
- 逐项结果：proof/hidden/tests.log，原始日志：proof/hidden/logs，复跑：bash tools/check_hidden.sh，资源核对：sha256sum -c --quiet proof/hidden/BUILD.sha256。片源只作本机参照，实机图册未收录动画镜头。
