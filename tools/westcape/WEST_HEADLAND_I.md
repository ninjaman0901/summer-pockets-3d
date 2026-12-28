# I · 西果园外岬

H 后续独立候选。原生地形、岸线、行走核验坐标，不含建筑、草木、磨痕渲染或剧情。地貌为作者设计，不是原作或现实岛屿的实测地形。仅做了 GLB 静态核验，实际人物手感、坡顶光照、阴影、遮挡和返程仍须由合并者在 Godot 实走。

## 构建

- 使用系统 Python 3、NumPy 和输入工程的 tools/ground_sampler.py；绘图另需 Matplotlib。脚本只接受独立的新临时输出目录。不要使用 python -O（会跳过断言）。不要在已扩过的 ground.glb 上叠加。
- 第一个参数是含 tools/ground_sampler.py、KamomeCove.glb 和原有地形约定的 H 工程。第二个参数是最新版 H ground.glb。默认先从 ground.glb 所在目录读取 terrain_contract.json、coast_walk.json、Seawall.glb，缺失时再到 H 的 assets/village/ 找；分开存放可显式指定 --contract / --coast / --wall。只有 H 的旧堤 C136..450 已截掉后才能运行。
- 第三个参数是不存在的输出子目录。若不需图，运行前设 WEST_MAP=0。输入用最新版 H，不要回填旧地形或旧合同。

~~~bash
W=$(mktemp -d /tmp/west-I.XXXXXXXX)
bash replay_west_i.sh "$H" "$SOURCE/ground.glb" "$W/ready" \
  --contract "$H/assets/village/terrain_contract.json" \
  --coast "$SOURCE/coast_walk.json" --wall "$SOURCE/Seawall.glb"
~~~

仅 ground.glb 与 terrain_contract.json 是候选工程资产，在独立 I 预览副本合并。其余全是坐标或核验材料。岸线字段尽管名字含 minus_0p82，合同 shoreline_reference_y 为 0；脚本按真实 Y=0 三角交线只改 X=-348 到 X=-396 的一段，其他字段按输入值保留。地形所有已有面索引保留为前缀，旧点只在该片肩坡增高。新面继续使用 IslandGround-col，2 m 网格交替对角；无叠层、无隐形桥、无扩岛专用碰撞。洞壁、旧堤、果园、房屋均不改。

## 定位与合并

Godot 米制坐标，X 向东，Y 向上，Z 向南。经现有 courtyard_west（林口至村西）→ naruse_orchard（W0 至 W108）原路到西果园。W108=(-373.752,3.269,112.536)，南行从果园坡的东侧离开原路；西侧 C452 依旧服务海湾，不把堤尾封作山门。C452 的西南偏西方向及向上游 3 处，面海外法线左右各 12°，每度一条、4 至 96 m 每 0.25 m 采样，100 条地形视线仍是开海。这里不含植被、建筑或镜头画面判断。

- west_headland_routes.json：routes 下四条实测坐标路径；points 为 XYZ，stations_xz 是设计控制点，width 只是建议留出的视觉磨痕宽，不是限制可走区。主脊 orchard_ridge 从 W108 经林缘坡畦至南岩肩；west_return 从南岩肩沿外海回北鞍，接主路反向至 W108；east_return 从南岩肩沿洞湾水道的陆侧回 W95，再沿 west_road_return 到 W108；high_crossing 连接西岩肩、山脊和东林缘。不要把全部四线画成公路，横穿和回游是自由踏行检查。标高取自实际支撑面，不含人物脚底或眼位增量。
- c452_beach.gentle：18.75 m，沿原果园坡回到第 22 点，再走原生缓坡到 (-389.07,0.623,135.66)；距水 1.61 m。细采样最大相邻高度差 1.33 cm。short：8.44 m，直接跨旧堤 6.33 cm 石坎。两条线均不改输入地面，优先验证缓线。旧石坎处短间距换算的角度不是持续坡面，返程需单独试。
- west_headland_qa.json：四套连续闭合 XYZ，均从 W108 到 W108；west_loop 247.3 m、east_loop 254.0 m、cross_loop 210.5 m、free_loop 212.8 m。最后一条用于刻意离开磨痕的林内测试，不要给它上色；其中约 104.7 m 离四线至少 3 m。建议双向正常走和按 Shift，检查膝高穿插与滞空。工程默认人物半径 0.29 m、眼高 1.65 m，按路径只控制朝向，不要逐点传送角色。
- west_dem.npz：before 和 after 的索引 [i,j] 对应 x[i]、z[j]；X=-432..-338；Z=100..238；间距 2 m；NaN 为原网格外，负值为水下。tri_xyz 为窗口内 GLB 三角，grade_deg 为真实面坡度，connected_32 为从 W108 连通的干三角，full_dry_connected_32 要求三顶点全高于 0.25m，net_dry_m2 是每面的新增干陆投影面积。用现有 ground_sampler.grid 和 sample_field 插值时不要改成双线性。
- west_sections.csv：Z=159.125 起每 0.25 m 一剖面，横向取最长连续干陆和保守步行区间。相邻洞壁取 KamomeSolids-colonly 三角裁到 Y=0 后的最西位置；water_gap_m 为同 Z 水平间隙，不等于全局欧氏最短距离。实测最窄采样约 13.81 m。全片按含水下外包极值算保守空隙至少 4.52 m。不要铺石跨水或向船、洞湾延伸。
- west_headland_audit.json：面积按 XZ 计，斜面实际表面积不重复计入。新增干陆 4018.415 m²；其中面坡度 <32° 的 3306.205 m²；从 W108 经相邻三角共享的干边连通的 3248.140 m²，扣除仅角点相触、陡岸和断片。要求三个顶点都高于 25 cm，仍有 3245.965 m²。terrain_clear_width_m 是中心线到最近非保守面距离的两倍，不含树冠、建筑和人物自身；四线最窄 4.656 m。不代表最终植被避让结果。
- west_headland_comparison.png 为同尺度静态投影，图中只有地形和试走轨迹，不是游戏截图。

### 颜色与后续小物

主材质继续走 civic_bank.gdshader 的 COLOR.rgb；未额外铺覆假土皮。坐标 Y=0 以下保留水下岩裙，最西干岸约 X=-419.23，最南约 Z=224.43；候选峰 (-388,13.477,176)。北坡自然畦带约 X=-389..-370、Z=144..163；西岩肩 (-401.9,7.800,166.7)，东侧林缘 (-357.5,4.521,185.6)，南岩肩 (-389.4,3.753,214.15)。建议在两侧分组留空，勿给西侧观海口和两条回游线种满树，勿在旧岸线复建硬墙。旧 H 的 shoreside.json 应先清除退休旧堤飘叶；此候选不改任何 H 的植被表，也不会将旧点反向写回。
