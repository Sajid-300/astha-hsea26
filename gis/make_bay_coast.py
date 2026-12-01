"""Bay of Bengal shoreline for the site study: Natural Earth 10 m coastline with the river estuaries cut at their mouths
(the Karnaphuli inside Patenga, and the Meghna, Tetulia and Pasur estuaries north of 22.25 N), so that a river bank
is not counted as the sea."""
import geopandas as gpd
from shapely.geometry import LineString, MultiLineString
c = gpd.read_file('raw/ne_coast.geojson').cx[88.5:93, 20.5:23.5]
def river(x, y):
    if 22.236 < y < 22.45 and 91.789 < x < 91.95: return True          # Karnaphuli
    if 88.9 < x < 91.5 and y > 22.25: return True                       # Sundarbans rivers, Pasur, Tetulia, Meghna
    return False
lines = []
for g in c.geometry:
    cur = []
    for x, y in g.coords:
        if river(x, y):
            if len(cur) > 1: lines.append(LineString(cur))
            cur = []
        else: cur.append((x, y))
    if len(cur) > 1: lines.append(LineString(cur))
gpd.GeoSeries([MultiLineString(lines)], crs=4326).to_file('raw/bay_coast.geojson', driver='GeoJSON')
