"""Dress only the two secondary hamlets; preserve local floor, frontage, and door access."""
from common import *
from pathlib import Path
import re
t=(B/'scripts/hamlet_finish.gd').read_text()
# index : kit, lime, cedar, roof, glass, letterbox, wall-board treatment
look={28:(37,"c7c5b2","805d4a","4b535a","4a6167","8d4436",1),
29:(31,"d3c9aa","87664a","435153","51646b","5d4541",2),
30:(32,"c2c2b1","654841","4a4543","5f6d70","a16745",0),
35:(39,"d6c4ae","785639","474b4c","606c66","69443d",1),
36:(33,"c6c8b5","5f5141","465364","516663","80362e",3),
41:(39,"c8c1aa","74594c","51555c","4d616a","93492c",0),
42:(31,"d6cbb0","795a4c","4a5357","53686e","754334",1),
43:(37,"c3c5b6","6d5344","3b464a","4e696b","384749",3),
44:(33,"cec7b5","785e43","45464c","55656c","9d4a40",2),
45:(34,"cfc6b4","6c5041","43515c","4c5f65","995341",0),
46:(32,"c1bb9c","845f49","5d5250","475c60","504136",1),
47:(40,"ddd5bb","71514a","464554","535860","703d33",3),
67:(39,"c8c1a5","856547","414b4f","54676a","964936",1),
68:(33,"c9c6b6","645647","525e62","4c605e","813c3d",3),
69:(37,"dbd1b8","84664e","534847","5a6563","913b36",0),
70:(38,"c2c3af","715648","42505d","536b65","683f34",2),
71:(32,"d7c6a8","83624b","434b52","475e67","755a43",3),
72:(40,"d4d1bf","75513f","445366","576567","834234",1),
73:(32,"c5b497","7f5c4b","544c46","475559","565d54",3)}
h=read('hamlets',A)
for i,w in look.items():
 assert h[i]['id']==h[w[0]]['id'] and h[i]['id'] in ('Tile','Blue')
t=t.replace('These eight standard kit houses only.', 'Standard H_Tile and H_Blue houses in three related clusters only.')
s='''# J: the village edge reuses the same metre-scale construction details on
# identical kits, with individual plaster, boards, tiles, trim and mailboxes.
const EDGE_LOTS := {
'''+''.join('\t%d: [%d,"%s","%s","%s","%s","%s",%d],\n'%((i,)+v) for i,v in look.items())+'}\n'
t=t.replace('static func dress(building: Node3D, lot_index: int) -> void:\n','''%sstatic func dress(building: Node3D, address: int) -> void:
	var row: Array = EDGE_LOTS.get(address, [])
	var lot_index: int = int(row[0]) if not row.is_empty() else address
'''%s)
t=t.replace('var profile: Array = TONES[lot_index]','''var profile: Array = TONES[lot_index].duplicate()
	if not row.is_empty():
		profile[0]=row[6]
		profile[1]=row[1]
		profile[2]=row[2]
		profile[3]=row[2]
		profile[5]=row[3]
		profile[8]=row[4]
		profile[9]=row[5]''').replace('_paint(profile, lot_index, height_m,','_paint(profile, address, height_m,')
(P/'scripts/hamlet_finish.gd').write_text(t)
print(len(look))
