"""Use npm install --prefix DIR three@0.170.0 esbuild then pass DIR."""

import base64, sys, json, subprocess, os, struct
from pathlib import Path

dep = Path(sys.argv[1]).resolve() / "node_modules"
models = {}
for f in sorted(Path("assets/village").glob("[BH]*.glb")):
    if f.stem == "H_Lines":
        continue
    data = f.read_bytes()
    assert data[:4] == b"glTF" and len(data) == struct.unpack_from("<I", data, 8)[0]
    p = Path("source_blender/village") / f.stem
    assert p.with_suffix(".obj").read_text().count("\nv ") > 100
    assert p.with_suffix(".mtl").read_text().count("newmtl") > 5
    assert p.with_suffix(".blend").stat().st_size > 10000
    stl = p.with_suffix(".stl").read_bytes()
    assert len(stl) == 84 + 50 * struct.unpack_from("<I", stl, 80)[0] > 84
    models[f.stem] = base64.b64encode(data).decode()
assert len(models) == 10
js = subprocess.check_output(
    [dep / ".bin/esbuild", "tools/village_view.js", "--bundle", "--minify"],
    env=dict(os.environ, NODE_PATH=str(dep)),
    text=True,
)
opts = "".join(
    f'<option value="{k}">{k[:3] if k.startswith("B") else "港后"}　{v}</option>'
    for k, v in zip(
        models,
        [
            "岛役场",
            "潮风食堂",
            "学校与泳池",
            "石阶民宅",
            "蓝墙二层宅",
            "咖啡店",
            "粗点心屋",
            "鲜鱼店",
            "日用品店",
            "瓦顶平屋",
        ],
    )
)
Path("proof/village/index.html").write_text(
    """<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>鸟白岛 · 建筑图册</title><style>body{margin:0;color:#174654;font:15px system-ui}section,nav,footer{position:fixed;left:4%;top:4%}nav{right:4%;left:auto}button,select,footer{border:none;background:white;color:inherit;border-radius:9px;padding:10px;font:inherit}button,select{cursor:pointer}button:hover,.on{background:#176978;color:white}footer{top:auto;bottom:4%}h2{margin:0 0 12px}#size{margin-top:8px}@media(max-width:620px){nav{top:auto;bottom:3%}footer{bottom:11%}}</style>
<section><h2>鸟白岛 · 建筑图册</h2><select>"""
    + opts
    + """</select><div id="size"></div></section>
<nav><button id="spin">旋转</button> <button id="zoom">放大</button> <button id="split">分解</button> <button id="reset">复位</button></nav>
<footer id="part">正在加载模型，请确保已开启 WebGL 2</footer><script>const models="""
    + json.dumps(models)
    + ";\n"
    + js
    + "</script><!--"
    + (dep / "three/LICENSE").read_text()
    + "--></html>"
)
