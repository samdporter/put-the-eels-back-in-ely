#!/usr/bin/env python3
"""Generate an offline overview from the checked-in EA Catchment Data Explorer GeoJSON."""
import json, math, os
from pathlib import Path
root = Path(__file__).resolve().parent.parent
width, height = 1000, 590
# Web Mercator, matching the interactive map, with extra room for callouts.
def merc(lon, lat):
    return math.radians(lon), math.log(math.tan(math.pi/4 + math.radians(lat)/2))
x0, y0 = merc(-1.25, 51.86)
x1, y1 = merc(.66, 52.89)
scale = min((width-100)/(x1-x0), (height-70)/(y1-y0))
def xy(c):
    x, y = merc(c[0], c[1]); return 50+(x-x0)*scale, height-35-(y-y0)*scale
def path(coords):
    return ' '.join(('M' if i == 0 else 'L') + f'{x:.1f},{y:.1f}' for i,(x,y) in enumerate(map(xy,coords)))
def render(data, polygons, stroke, fill, sw, opacity):
    out=[]
    for f in data['features']:
        g=f['geometry']; t=g['type']; c=g['coordinates']
        if polygons and t in ('Polygon','MultiPolygon'):
            polys=[c] if t=='Polygon' else c
            d=' '.join(path(ring)+' Z' for poly in polys for ring in poly)
        elif not polygons and t in ('LineString','MultiLineString'):
            d=' '.join(map(path,[c] if t=='LineString' else c))
        else: continue
        out.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}" fill-rule="evenodd"/>')
    return '\n'.join(out)
south=json.loads((root/'assets/data/south-level.geojson').read_text())
wider=json.loads((root/'assets/data/cam-ely-ouse.geojson').read_text())
upper=json.loads((root/'assets/data/bedford-ouse-river.geojson').read_text())
river=json.loads((root/'assets/data/great-ouse-open-rivers.geojson').read_text())
svg=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 590" role="img" aria-labelledby="title desc"><title id="title">Ely and the Great Ouse: an overview</title><desc id="desc">A geographic overview locating the Great Ouse headwaters, Ely and King's Lynn, with the Cam and Ely Ouse management catchment and South Level mapped from Environment Agency data. River lines are shown only where included in those data.</desc><rect width="1000" height="590" fill="#e8ede1"/><path d="M0 0H1000V590H0Z" fill="none" stroke="#c3d2c0" stroke-width="3"/>''']
if os.environ.get('BASIN_SOURCE'):
    basin=json.loads(Path(os.environ['BASIN_SOURCE']).read_text())
    svg.append(render(basin,True,'#aa7b42','#e8d6ac',2,.75))
svg += [render(wider,True,'#99ad91','#dbe6d3',.8,.8),render(south,True,'#467759','#a8c99f',1.5,.85),render(wider,False,'#6da3b1','none',1.1,.8),render(south,False,'#3c8199','none',2,1),render(upper,False,'#3c8199','none',2,1),render(river,False,'#286b88','none',2,1)]
for lon,lat,label,dx,dy in [(-1.0952,52.0165,'HEADWATERS',12,5),(-.4667,52.1362,'BEDFORD',12,-9),(.2636,52.3987,'ELY',12,-10),(.395,52.753,"KING’S LYNN",12,-9)]:
    x,y=xy((lon,lat));svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="#b96038" stroke="#fff" stroke-width="2"/><text x="{x+dx:.1f}" y="{y+dy:.1f}" fill="#244a3b" font-family="Arial,sans-serif" font-size="13" font-weight="bold" letter-spacing="1">{label}</text>')
svg.append('<text x="30" y="38" fill="#496858" font-family="Arial,sans-serif" font-size="12" font-weight="bold" letter-spacing="2">GREAT OUSE · PLACES &amp; CATCHMENTS</text><text x="30" y="560" fill="#496858" font-family="Arial,sans-serif" font-size="11">Environment Agency Catchment Data Explorer · Contains OS data © Crown copyright and database rights 2026</text></svg>')
Path(os.environ.get('MAP_OUTPUT', str(root/'assets/images/catchment-overview.svg'))).write_text('\n'.join(svg))
