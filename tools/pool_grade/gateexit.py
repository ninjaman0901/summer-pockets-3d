# Entry 22 is right inside the double gate. It does not park a floating
# camera or bypass the E interaction. Standard 65-degree visitor view.
from pathlib import Path
import sys
base=Path(sys.argv[1]);stage=Path(sys.argv[2])
p=stage/'scripts/main_island.gd'
s=p.read_text()
if '"gateexit": [' not in s:
    s=s.replace('\t"pooldescent": [','\t"gateexit": [Vector3(-288.65000,26.44500,-163.65000),Vector3(-286.15000,23.41500,-183.65000),65.0],\n\t"pooldescent": [',1)
assert s.count('"gateexit": [')==1
p.write_text(s)
s=(base/'run-cape.sh').read_text().replace('  海堤小卖铺：','  22 gateexit   校内朝外，E 开门；出校右转沿泳池下坡到住宅\n  海堤小卖铺：').replace('  21|lowerlane) key=lowerlane ;;','  21|lowerlane) key=lowerlane ;;\n  22|gateexit) key=gateexit ;;')
(stage/'run-cape.sh').write_text(s)
p=stage/'project.godot'
p.write_text(p.read_text().replace('Torishirojima · Anime Harbor"','Torishirojima · Pool Grade"'))


# Derive the printed M legend from the very same 3D path G measures.
p=stage/'scripts/island_atlas.gd'
s=p.read_text()
if 'var _school_m :=' not in s:
    assert '上学路  375 m' in s
    s=s.replace('var _spur_m := 0.','var _spur_m := 0.\nvar _school_m := 0.',1)
    s=s.replace('\tvar spur:Array =', '''\tvar to_school:Array=preload("res://assets/village/school_grade.json").data.route
\tfor i in range(1,to_school.size()):
\t\tvar p0:Array=to_school[i-1]
\t\tvar p1:Array=to_school[i]
\t\t_school_m+=Vector3(p0[0],p0[1],p0[2]).distance_to(Vector3(p1[0],p1[1],p1[2]))
\tvar spur:Array =''',1)
    s=s.replace('"上学路  375 m"','"上学路  %.0f m" % _school_m',1)
    assert '_school_m+=' in s and '375 m' not in s
    p.write_text(s)

