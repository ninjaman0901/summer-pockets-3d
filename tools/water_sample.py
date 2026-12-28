from pathlib import Path
import sys
base=Path(sys.argv[1])/'lighting/anime_building.gdshader'
dest=Path(sys.argv[2]).resolve()
assert dest.is_relative_to('/tmp') and dest!=base.resolve()
s=base.read_text()
token='\t\t\tSPECULAR=.5*(1.-rail.a);'
assert s.count(token)==1 and 'cd_surface' not in s
frag=Path(__file__).with_name('cave_light.gdshaderinc').read_text()
s=s.replace(token,token+'\n'+'\n'.join('\t\t\t'+row for row in frag.splitlines()))
assert s.count('{')==s.count('}')
dest.write_text(s)
