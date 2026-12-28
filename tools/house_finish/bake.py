from pathlib import Path
import json,math
from look import read_glb,P
import numpy as np
D=Path(__file__).resolve().parent
assert D.parent.parent==Path('/tmp') and D.parent.name.startswith('HouseFinishI.')
#                lime   board  frame  joint roof   porch  stone  glass  box  pot   flower reed
PALETTE={
 31:[1,'cfc4aa','795a47','765443','453933','475261','495353','918b7b','536765','883d33','916959','d99e88','ba9960'],
 32:[0,'bbb8a8','7e654f','735d4f','4d423a','404848','5b6661','827d71','4c6266','614e3c','75614b','d5c38c','ad905b'],
 33:[2,'c2c7bf','596162','685448','453d36','535c61','465a5c','8b887d','52646f','733f38','a46a51','cf949c','ad9464'],
 34:[3,'d7c8b0','896950','77523b','4b3529','4b4a48','665544','9b9082','536664','52635e','916448','d9bf8a','a8946e'],
 37:[0,'c5c3ac','665142','80634c','44342c','454d57','706859','8c8a81','566669','8f4336','9c715b','799159','b29565'],
 38:[1,'cfc2a5','604c3d','76563b','453531','4c5457','4b5754','928875','516566','654b3c','95604b','d2a291','b18e59'],
 39:[0,'bec4b7','715e4d','685446','483c32','434a50','4c5765','858177','4e6369','954137','776558','e2c381','b99c63'],
 40:[2,'cdc7b3','686055','795f45','483e35','505659','575852','928e82','51616c','52584e','946a54','ca8f80','ab9464'],
}
def tint(color, ratio):
 return ''.join('%02x'%min(255,round(int(color[a:a+2],16)*ratio)) for a in (0,2,4))
def design(house):
 style,lime,brown,cedar,joint,tile,cap,stone,glass,mail,pot,petal,reed=PALETTE[house]
 tall=house in [31,33,34,38,40]
 height=5.86 if tall else 3.56
 parts=[]
 groups=[]
 def box(x,y,z,w,h,d,tone,pitch=0.):
  parts.append([round(t,5) for t in [x,y,z,w,h,d]]+[tone,round(pitch,6)])
  groups.append(section)
 def side(s,u,y,r,w,h,d,c):
  box(s*r,y,u,d,h,w,c)
 # Additional timber purlin under the existing pedestrian awning. Ribs
 # follow its actual slope at a fixed normal offset, not world-up steps.
 section='porch'
 pitch=math.atan2(.38,.93)
 box(0,2.527,2.725,5.722,.128,.146,cedar)
 if house in (31,33,37,39,40):
  box(0,2.534,2.892,5.854,.081,.060,joint)
 n={31:22,32:12,33:13,34:9,37:16,38:20,39:11,40:14}[house]
 raised=house in (31,37,38)
 for i in range(n+1):
  x=(i/n-.5)*5.782
  box(x,2.76+.070*math.cos(pitch),2.445+.070*math.sin(pitch),.034 if raised else .022,.032 if raised else .023,.954,tint(cap,1.16 if raised else 1.14),pitch)
 # Distinct fascia profiles; all under existing limits of overhang.
 if house in (32,34,38):
  for x in (-2.65,-1.61,-.54,.54,1.61,2.65):
   box(x,2.69,2.434,.074,.083,.961,joint,pitch)
 # Recessed mortar shadow and small ventilation grilles framed between
 # the original gable battens, on the elevations exposed to the lane.
 visible={31:[1],32:[-1],33:[1],34:[1,-1],37:[1],38:[-1],39:[1],40:[-1,1]}[house]
 for s in visible:
  section='gable'
  for bit in ([-1,1] if house in (32,38,39) else [-1]):
   c=-.23+bit*.4464
   y=height+(.519 if house in (37,39) else .60)
   side(s,c,y,2.736,.565,.344,.046,tint(joint,.53))
   for sign in (-1,1):
    side(s,c+sign*.286,y,2.758,.038,.372,.074,cedar)
    side(s,c,y+.183*sign,2.772,.536,.039,.068,cedar)
   for i in range(4):
    side(s,c,y-.109+i*.072,2.78,.542,.027,.054,tint(cedar,.85))
 # Side elevation frame rails and storm panel pockets, never over a door.
 for s in [-1,1]:
  section='trim'
  for z in (-2.288,1.540):
   side(s,z,(height+1.)*.5,2.739,.097,height-1.008,.068,joint)
  # Lap the whole 130mm overlap between the original gable and
  # stock plaster wall, and the stone/sill edge at 250..350mm.
  side(s,-.230,height-.061,2.776,4.333,.173,.129,cedar)
  side(s,-.230,.319,2.801,4.438,.151,.051,cedar)
  if tall:
   side(s,-.232,3.215,2.763,4.220,.127,.092,joint)
  if s in visible and house in (31,33,37,38,40):
   section='storm'
   c=-1.747
   y=1.82
   level=1.344
   side(s,c,y,2.745,.782,level,.069,joint)
   for i in range(5):
    side(s,c+(i-2)*.142,y,2.789,.135,level-.059,.048,tint(brown,[.90,.95,1.0,.93,1.02][i]))
   for sign in [-1,1]:
    side(s,c,y+sign*(level*.5-.034),2.817,.824,.065,.089,cedar)
   if tall and house in (33,38):
    side(s,-.23,5.142,2.802,2.447,.065,.217,cedar)
  if s in visible and house in (32,34,39):
   # One high window visor protecting the side opening; the top cap
   # laps the wall, and brackets tie it directly back to the trim.
   section='visor'
   side(s,-.228,2.573,2.823,2.347,.075,.225,joint)
   side(s,-.228,2.613,2.82,2.409,.044,.244,cap)
   for j in [-1,1]:
    side(s,-.228+j*1.078,2.488,2.798,.066,.151,.178,cedar)
 if tall:
  section='rail'
  box(0.,3.217,1.927,5.405,.102,.066,joint)
  box(0.,3.217,-2.387,5.399,.098,.06,joint)
 # Upper storey: a few woven blinds, ragged rolled hems at different
 # levels. Screens on the single storey occupy only the NON-door pane.
 def screen(x,y,w,h,z,back):
  # z is the reed centre plane. Tiny projecting stops tie it to the rail.
  box(x,y-h/2,z,w,h,.020,reed)
  for off in [-1,1]:
   box(x+off*(w*.5-.065),y-.018,(back+z)*.5,.044,.082,z-back+.044,joint)
  box(x,y,z+.001,w+.074,.048,.067,tint(reed,.68))
  box(x,y-h+.006,z+.007,w+.043,.057,.065,tint(reed,.85))
  for i in range(1,int((h-.028)/.041)):
   box(x,y-i*.041,z+.010,w-.009,.010,.015,tint(reed,.76 if i%4==0 else .85))
  for sign in (-1,1):
   box(x+sign*w*.345,y-h*.50,z+.022,.014,h-.028,.018,joint)
 section='reed'
 if house in (31,34,38,40):
  c={31:1.28,34:-1.28,38:-1.28,40:1.28}[house]
  screen(c,5.112,1.983,{31:.683,34:1.151,38:.905,40:1.317}[house],2.118,1.891)
 if house in (32,33,37):
  screen({32:1.616,33:.53,37:1.126}[house],2.404,{32:.952,33:.954,37:2.031}[house],{32:.705,33:1.002,37:.493}[house],2.299,2.199)
 if house in (34,38):
  section='hood'
  for q in [-1,1]:
   box(q*1.28,5.212,2.013,2.333,.068,.248,cedar)
   box(q*1.28,5.255,2.018,2.382,.051,.273,cap)
 if house in (31,33,40):
  # Closed end boards to the original balcony; main handrail remains.
  section='veranda'
  for s in (-1,1):
   side(s,2.331,4.144,2.766,.649,.066,.085,joint)
   for j in range(4):
    side(s,2.110+j*.137,3.844,2.767,.052,.593,.052,cedar)
 return parts,groups

def write():
 definitions={}
 for house in PALETTE:
  definitions[house],labels=design(house)
  print('Hm%d: %3d pieces'% (house,len(definitions[house])),{label:labels.count(label) for label in dict.fromkeys(labels)})
 p='{\n'+''.join('\t%d: %s,\n'%(k,json.dumps(v)) for k,v in PALETTE.items())+'}'
 d='{\n'+''.join('\t%d: [\n'%k+''.join('\t\t'+json.dumps(row,separators=(',',':'))+',\n' for row in v)+'\t],\n' for k,v in definitions.items())+'}'
 (D/'hamlet_finish.gd').write_text((D/'template.gd').read_text().replace('%PALETTE%',p).replace('%RECIPE%',d))
if __name__=='__main__':write()
