#!/usr/bin/env python3
"""Make a composite map from the separately obtained HydroBASINS source and checked-in open data.
Usage: python scripts/basin-overview.py /path/to/dissolved-basin.geojson
"""
import json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parent.parent
W,H=1600,1000
im=Image.new('RGB',(W,H),'#e8ede1'); draw=ImageDraw.Draw(im)
def merc(lon,lat): return math.radians(lon), math.log(math.tan(math.pi/4+math.radians(lat)/2))
x0,y0=merc(-1.25,51.86); x1,y1=merc(.66,52.89); scale=min((W-160)/(x1-x0),(H-180)/(y1-y0))
def xy(c):
 x,y=merc(c[0],c[1]); return (80+(x-x0)*scale,H-95-(y-y0)*scale)
def load(path): return json.loads(Path(path).read_text())
def polygon(f, fill, outline):
 g=f['geometry']; t=g['type']; c=g['coordinates']; polys=[c] if t=='Polygon' else c if t=='MultiPolygon' else []
 for poly in polys:
  if poly: draw.polygon([xy(p) for p in poly[0]],fill=fill,outline=outline,width=2)
def lines(f, color, width):
 g=f['geometry'];t=g['type'];c=g['coordinates']; seq=[c] if t=='LineString' else c if t=='MultiLineString' else []
 for line in seq:
  if len(line)>1:draw.line([xy(p) for p in line],fill=color,width=width,joint='curve')
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
regular=ImageFont.truetype(font,18); label=ImageFont.truetype(bold,20); title=ImageFont.truetype(bold,22)
for f in load(sys.argv[1])['features']:polygon(f,'#e7d5ad','#aa7b42')
for f in load(root/'assets/data/cam-ely-ouse.geojson')['features']:polygon(f,'#d1dfca','#9cad94')
for f in load(root/'assets/data/south-level.geojson')['features']:polygon(f,'#a8c99f','#467759')
for fn in ['cam-ely-ouse.geojson','south-level.geojson','bedford-ouse-river.geojson','great-ouse-open-rivers.geojson']:
 for f in load(root/'assets/data'/fn)['features']: lines(f,'#3c8199',3)
for lon,lat,name,dx,dy in [(-1.0952,52.0165,'HEADWATERS',14,0),(-.4667,52.1362,'BEDFORD',14,-23),(.2636,52.3987,'ELY',14,-25),(.395,52.753,'KING’S LYNN',14,-25)]:
 x,y=xy((lon,lat));draw.ellipse((x-7,y-7,x+7,y+7),fill='#b96038',outline='white',width=3);draw.text((x+dx,y+dy),name,font=label,fill='#244a3b',stroke_width=2,stroke_fill='#e8ede1')
draw.text((45,25),'GREAT OUSE · MODELLED DRAINAGE BASIN',font=title,fill='#294f3e')
draw.text((45,60),'Gold: HydroBASINS model  •  Green: Environment Agency Cam and Ely Ouse  •  Dark green: South Level',font=regular,fill='#385c49')
draw.text((45,H-67),'HydroBASINS: © WWF (2006–2022)  |  EA Catchment Data Explorer  |  OS data © Crown copyright 2026',font=regular,fill='#385c49')
im.save(root/'assets/images/great-ouse-basin-overview.png',optimize=True)
