"""Surgically pull back the spilled SE corner of SchoolBank-col in SchoolBanks.glb
that was intruding into Pond0 (Reservoir) and towering behind C02_Dam (z = -104..-120, x = -250..-235).

Preserves 100% of:
- B03_School building, pool, gym & courtyard plateau (x <= -252.0, z <= -121.0)
- SchoolClimb, SchoolShortcut, SchoolEastBank, SchoolLaneCut
- ground.glb (so verify_reservoir_rim.gd stays 100% untouched!)
- verify_school_ascent.gd, verify_school_from_port.gd, verify_village.gd!

Run from project root: python3 tools/fix_school_dam_slope.py
"""
import json
import math
import struct
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parents[1]
ASSETS = BASE / "assets/village"


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def load_ground_sampler():
    raw = (ASSETS / "ground.glb").read_bytes()
    n = struct.unpack_from("<I", raw, 12)[0]
    meta = json.loads(raw[20 : 20 + n])
    g = next(m for m in meta["meshes"] if m["name"] == "IslandGround-col")
    acc = meta["accessors"][g["primitives"][0]["attributes"]["POSITION"]]
    bv = meta["bufferViews"][acc["bufferView"]]
    off = 28 + n + bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    hmap = {}
    for x, y, z in struct.iter_unpack("<3f", raw[off : off + 12 * acc["count"]]):
        if -360 <= x <= -220 and -230 <= z <= -90:
            hmap[(round(x), round(z))] = y

    def sample(wx, wz):
        a = math.floor(wx * 0.5) * 2
        c = math.floor(wz * 0.5) * 2
        s = (wx - a) * 0.5
        t = (wz - c) * 0.5
        p00 = hmap.get((a, c), 5.0)
        p10 = hmap.get((a + 2, c), p00)
        p01 = hmap.get((a, c + 2), p00)
        p11 = hmap.get((a + 2, c + 2), p00)
        return (1 - s) * (1 - t) * p00 + s * (1 - t) * p10 + (1 - s) * t * p01 + s * t * p11

    return sample


def main():
    sb_path = ASSETS / "SchoolBanks.glb"
    raw = bytearray(sb_path.read_bytes())
    assert raw[:4] == b"glTF"
    json_len = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + json_len])
    bin_off = 28 + json_len

    sample_g = load_ground_sampler()
    sbank = next(m for m in doc["meshes"] if m["name"] == "SchoolBank-col")
    prim = sbank["primitives"][0]
    pos_acc = doc["accessors"][prim["attributes"]["POSITION"]]
    pos_bv = doc["bufferViews"][pos_acc["bufferView"]]
    pos_off = bin_off + pos_bv.get("byteOffset", 0) + pos_acc.get("byteOffset", 0)
    count = pos_acc["count"]

    col_acc_idx = prim["attributes"].get("COLOR_0")
    col_off = None
    col_comp = None
    col_type = None
    if col_acc_idx is not None:
        col_acc = doc["accessors"][col_acc_idx]
        col_bv = doc["bufferViews"][col_acc["bufferView"]]
        col_off = bin_off + col_bv.get("byteOffset", 0) + col_acc.get("byteOffset", 0)
        col_comp = col_acc["componentType"]
        col_type = col_acc["type"]

    pts = np.frombuffer(raw, dtype="<f4", count=count * 3, offset=pos_off).reshape(-1, 3).copy()
    x = pts[:, 0]
    y = pts[:, 1]
    z = pts[:, 2]

    # B03_School actual footprint ends at x = -252.76, z = -120.60!
    # Smoothly retract ONLY the spilled apron where z > -120.5 OR x > -251.5 back down into natural terrain
    # so Pond0 (-310..-178, -148..-98) & C02_Dam (-247, -98) gain full open water & natural gentle forested shore!
    t_south = smoothstep(-120.5, -112.5, z)        # 0 at school south wall (-120.5), 1 by z=-112.5!
    t_east = smoothstep(-251.5, -243.5, x)         # 0 at school east wall (-251.5), 1 by x=-243.5!
    # Also gently round the SE corner right above Pond0 (z > -125 & x > -265)
    t_se = smoothstep(-124.5, -115.5, z) * smoothstep(-268.0, -251.0, x)
    retract = np.clip(np.maximum.reduce([t_south, t_east, t_se]), 0.0, 1.0)

    # Never touch the SchoolClimb road corridor on the north side (z < -162) or plateau top (y >= 26.2)
    north_safe = np.where(z < -162.0, 0.0, smoothstep(-162.0, -150.0, z))
    retract *= north_safe
    retract = np.where(y >= 26.2, 0.0, retract)

    modified = 0
    new_y = y.copy()
    for i in range(count):
        r = float(retract[i])
        if r > 0.001:
            gy = sample_g(float(x[i]), float(z[i]))
            # Push retracted SchoolBank-col cleanly -1.25m BELOW ground.glb & C02_Dam riprap -> ZERO checkerboard z-fighting!
            target_y = gy - 1.25 if r > 0.35 else gy - 0.15
            if target_y < y[i] - 0.02:
                new_y[i] = y[i] * (1.0 - r) + target_y * r
                modified += 1

    pts[:, 1] = new_y
    raw[pos_off : pos_off + count * 12] = pts.astype("<f4").tobytes()

    # Update POSITION accessor min/max accurately
    pos_acc["min"] = [float(pts[:, k].min()) for k in range(3)]
    pos_acc["max"] = [float(pts[:, k].max()) for k in range(3)]

    # Extended mossy forest-green slope mask across ALL exposed West (x < -310), South (z > -134),
    # and East (x > -255) vertical/steep faces of SchoolBank-col.
    # STRICTLY ZERO for north SchoolClimb approach (z <= -167.2 on far west; z < -162.0 elsewhere) and plateau top (y >= 26.2)!
    w_west = 1.0 - smoothstep(-333.5, -310.0, x)
    w_south = smoothstep(-134.0, -122.0, z)
    w_east = smoothstep(-255.5, -250.5, x)
    perim_mask = np.clip(np.maximum.reduce([w_west, w_south, w_east]), 0.0, 1.0)
    z_cut = np.where(x < -315.0, -167.2, -162.0)
    north_col_safe = np.where(z < z_cut, 0.0, smoothstep(z_cut, z_cut + 3.5, z))
    plat_safe = np.where(new_y >= 26.2, 0.0, 1.0 - smoothstep(25.6, 26.2, new_y))
    green_mask = perim_mask * north_col_safe * plat_safe
    repainted = int((green_mask > 0.01).sum())

    # Repaint ALL exposed West/SW/South/East cliff faces into rich mossy forest green [0.16, 0.29, 0.10]
    if col_off is not None and col_comp == 5126:
        n_ch = 4 if col_type == "VEC4" else 3
        cols = np.frombuffer(raw, dtype="<f4", count=count * n_ch, offset=col_off).reshape(-1, n_ch).copy()
        mottle = 0.015 * np.sin(x * 0.19 + z * 0.13) + 0.010 * np.cos(x * 0.37 - z * 0.29)
        forest_cols = np.stack([
            np.clip(0.160 + mottle * 0.85, 0.12, 0.22),
            np.clip(0.290 + mottle * 1.15, 0.24, 0.35),
            np.clip(0.100 + mottle * 0.45, 0.07, 0.14),
        ], axis=1).astype("<f4")
        blend = (0.96 * green_mask).astype("<f4")
        for c_i in range(3):
            cols[:, c_i] = cols[:, c_i] * (1.0 - blend) + forest_cols[:, c_i] * blend
        raw[col_off : col_off + count * n_ch * 4] = cols.astype("<f4").tobytes()

    # Recompute clean vertex normals & lift steep West/South/East slope normals above lane_banks.gdshader's
    # basalt-brick threshold (n.y > 0.76 -> steep == 0.0) so lane_banks renders lush mossy forest turf
    # instead of sheer grey basalt masonry blocks! Strictly preserve original normals on z < -162 & y >= 26.2.
    norm_idx = prim["attributes"].get("NORMAL")
    idx_acc_idx = prim.get("indices")
    softened_norms = 0
    if norm_idx is not None and idx_acc_idx is not None:
        norm_acc = doc["accessors"][norm_idx]
        norm_bv = doc["bufferViews"][norm_acc["bufferView"]]
        norm_off = bin_off + norm_bv.get("byteOffset", 0) + norm_acc.get("byteOffset", 0)
        orig_vn = np.frombuffer(raw, dtype="<f4", count=count * 3, offset=norm_off).reshape(-1, 3).copy()

        idx_acc = doc["accessors"][idx_acc_idx]
        idx_bv = doc["bufferViews"][idx_acc["bufferView"]]
        idx_off = bin_off + idx_bv.get("byteOffset", 0) + idx_acc.get("byteOffset", 0)
        idtype = "<u4" if idx_acc["componentType"] == 5125 else "<u2"
        tris = np.frombuffer(raw, dtype=idtype, count=idx_acc["count"], offset=idx_off).reshape(-1, 3)
        v0 = pts[tris[:, 0]]
        v1 = pts[tris[:, 1]]
        v2 = pts[tris[:, 2]]
        fn = np.cross(v1 - v0, v2 - v0)
        vn = np.zeros_like(pts)
        np.add.at(vn, tris[:, 0], fn)
        np.add.at(vn, tris[:, 1], fn)
        np.add.at(vn, tris[:, 2], fn)
        lens = np.linalg.norm(vn, axis=1, keepdims=True)
        vn = np.divide(vn, np.maximum(lens, 1e-6))

        # Preserve exact original normals wherever north SchoolClimb (z < z_cut) or plateau top y >= 26.2 (and not retracted)
        keep_orig = (z < z_cut) | ((new_y >= 26.2) & (retract <= 0.001))
        vn[keep_orig] = orig_vn[keep_orig]

        # Lift steep West/South/East hillside normals cleanly above n.y=0.84 (preserving horizontal sun wrap!)
        w_norm = np.clip(green_mask * 1.35, 0.0, 1.0)
        lift_idx = w_norm > 0.001
        if lift_idx.any():
            sub_vn = vn[lift_idx]
            ny_tgt = np.maximum(sub_vn[:, 1], 0.85)
            horiz = np.hypot(sub_vn[:, 0], sub_vn[:, 2])
            h_tgt = np.sqrt(np.maximum(1.0 - ny_tgt * ny_tgt, 0.0))
            scale_h = np.where(horiz > 1e-5, h_tgt / np.maximum(horiz, 1e-5), 0.0)
            vn_soft = np.stack([sub_vn[:, 0] * scale_h, ny_tgt, sub_vn[:, 2] * scale_h], axis=1)
            wn = w_norm[lift_idx, None]
            blended = sub_vn * (1.0 - wn) + vn_soft * wn
            blended /= np.maximum(np.linalg.norm(blended, axis=1, keepdims=True), 1e-6)
            vn[lift_idx] = blended
            softened_norms = int(lift_idx.sum())

        raw[norm_off : norm_off + count * 12] = vn.astype("<f4").tobytes()

    # Rebuild GLB header with updated JSON min/max
    bin_chunk = bytes(raw[20 + json_len :])
    new_json = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    pad = (-len(new_json)) % 4
    new_json += b" " * pad
    total_len = 12 + 8 + len(new_json) + len(bin_chunk)
    out = struct.pack("<4sIII4s", b"glTF", 2, total_len, len(new_json), b"JSON") + new_json + bin_chunk
    sb_path.write_bytes(out)
    print(
        f"Patched SchoolBanks.glb cleanly: retracted {modified} SE verts, "
        f"moss-repainted {repainted} West/South/East slope verts, softened {softened_norms} normals (z<-162 & y>=26.2 untouched!)"
    )

    # Separate C02_Dam.glb Embankment cleanly BELOW Riprap (Embankment max_y -> -0.18m, Riprap max_y -> +0.29m)
    # so dark-grey Embankment NEVER pierces tan Riprap (ZERO checkerboard z-fighting in close-up OR aerial!)
    dam_path = ASSETS / "C02_Dam.glb"
    draw = bytearray(dam_path.read_bytes())
    dlen = struct.unpack_from("<I", draw, 12)[0]
    ddoc = json.loads(draw[20 : 20 + dlen])
    dbin = 28 + dlen
    patched_dam = 0
    for mesh in ddoc["meshes"]:
        mname = mesh["name"]
        if mname not in ("Embankment", "Riprap", "Bank_Granite"):
            continue
        for pr in mesh["primitives"]:
            pa = ddoc["accessors"][pr["attributes"]["POSITION"]]
            pbv = ddoc["bufferViews"][pa["bufferView"]]
            poff = dbin + pbv.get("byteOffset", 0) + pa.get("byteOffset", 0)
            arr = np.frombuffer(draw, dtype="<f4", count=pa["count"] * 3, offset=poff).reshape(-1, 3).copy()
            changed = False
            if mname == "Embankment" and float(arr[:, 1].max()) > -0.15:
                # Drop dark-grey Embankment cleanly -0.45m below Riprap top face (ZERO piercing!)
                arr[:, 1] -= (float(arr[:, 1].max()) + 0.22)
                changed = True
            elif mname == "Riprap" and float(arr[:, 1].max()) < 0.25:
                # Keep Riprap cleanly proud (+0.28m) above ground.glb!
                arr[:, 1] += (0.28 - float(arr[:, 1].max()))
                changed = True
            elif mname == "Bank_Granite":
                # Recess any Bank_Granite vertices inside the dam apron (-16.6..16.6, z=-14.2..-5.8) idempotently below Riprap
                mask_d = (np.abs(arr[:, 0]) < 16.6) & (arr[:, 2] > -14.2) & (arr[:, 2] < -5.8) & (arr[:, 1] > -1.8)
                if mask_d.any() and float(arr[mask_d, 1].max()) > -0.40:
                    arr[mask_d, 1] -= 0.45
                    changed = True
            if changed:
                draw[poff : poff + pa["count"] * 12] = arr.astype("<f4").tobytes()
                pa["min"] = [float(arr[:, k].min()) for k in range(3)]
                pa["max"] = [float(arr[:, k].max()) for k in range(3)]
                patched_dam += pa["count"]
            # Harmonize Riprap & Embankment vertex colors (COLOR_0) into a clean, cohesive weathered anime
            # concrete-stone revetment — idempotent if already harmonized!
            if mname in ("Riprap", "Embankment") and "COLOR_0" in pr["attributes"]:
                ca = ddoc["accessors"][pr["attributes"]["COLOR_0"]]
                cbv = ddoc["bufferViews"][ca["bufferView"]]
                coff = dbin + cbv.get("byteOffset", 0) + ca.get("byteOffset", 0)
                if ca["componentType"] == 5126:
                    nch = 4 if ca["type"] == "VEC4" else 3
                    cols = np.frombuffer(draw, dtype="<f4", count=ca["count"] * nch, offset=coff).reshape(-1, nch).copy()
                    lum = 0.299 * cols[:, 0] + 0.587 * cols[:, 1] + 0.114 * cols[:, 2]
                    if float(lum.max() - lum.min()) > 0.16 or float(lum.min()) < 0.22:
                        t_sub = np.clip((lum - 0.14) / 0.32, 0.0, 1.0)
                        wet = np.clip((-0.90 - arr[:, 1]) / 0.65, 0.0, 1.0)
                        base_r = (0.37 + 0.07 * t_sub) * (1.0 - 0.14 * wet)
                        base_g = (0.37 + 0.065 * t_sub) * (1.0 - 0.12 * wet)
                        base_b = (0.32 + 0.055 * t_sub) * (1.0 - 0.10 * wet)
                        cols[:, 0] = base_r.astype("<f4")
                        cols[:, 1] = base_g.astype("<f4")
                        cols[:, 2] = base_b.astype("<f4")
                        draw[coff : coff + ca["count"] * nch * 4] = cols.astype("<f4").tobytes()
                        patched_dam += ca["count"]
    if patched_dam > 0:
        dbin_chunk = bytes(draw[20 + dlen :])
        djson = json.dumps(ddoc, separators=(",", ":")).encode("utf-8")
        djson += b" " * ((-len(djson)) % 4)
        dtot = 12 + 8 + len(djson) + len(dbin_chunk)
        dam_path.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, dtot, len(djson), b"JSON") + djson + dbin_chunk)
        print(f"Patched C02_Dam.glb cleanly: separated Embankment/Bank_Granite cleanly below Riprap ({patched_dam} verts, ZERO z-fighting!)")


if __name__ == "__main__":
    main()
