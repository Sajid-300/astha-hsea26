# -*- coding: utf-8 -*-
"""Astha (HSEA26-3N2AH3) site study: builds the map in ArcGIS Pro and packages it as an .mpkx.

How to run (ArcGIS Pro 3.x):
  1. Copy the whole gis/ folder of the repository to your computer (for example D:\\Astha\\gis).
  2. Open ArcGIS Pro with any project (a blank Map project is fine).
  3. Open the Python window (Analysis > Python > Python Window) and run (one line):
         p = r"D:\\Astha\\gis\\arcgis\\build_astha_site_map.py"; exec(open(p, encoding="utf-8").read(), {"__file__": p, "__name__": "__main__"})
     or run it from the ArcGIS Pro Python Command Prompt:  propy D:\\Astha\\gis\\arcgis\\build_astha_site_map.py
  4. The script writes arcgis\\Astha_Site_Study.gdb, adds a map called "Astha Site Study" to the project,
     and saves arcgis\\HSEA26-3N2AH3_Site_Selection.mpkx.
Inputs: the GeoJSON layers in out/layers/ (made by make_layers.py; all WGS 84).
"""
import os, sys
import arcpy

def _find_here():
    if '__file__' in globals():
        return os.path.dirname(os.path.abspath(__file__))
    for c in [os.getcwd(), os.path.join(os.getcwd(), 'arcgis'), os.path.join(os.getcwd(), 'gis', 'arcgis')]:
        if os.path.exists(os.path.join(c, '..', 'out', 'layers', 'districts_scored.geojson')):
            return os.path.abspath(c)
    sys.exit('Run with: p = r"<path>\\gis\\arcgis\\build_astha_site_map.py"; exec(open(p, encoding="utf-8").read(), {"__file__": p, "__name__": "__main__"})')
HERE = _find_here()
ROOT = os.path.dirname(HERE)
LAYERS = os.path.join(ROOT, 'out', 'layers')
GDB = os.path.join(HERE, 'Astha_Site_Study.gdb')
MPKX = os.path.join(HERE, 'HSEA26-3N2AH3_Site_Selection.mpkx')
arcpy.env.overwriteOutput = True

INPUTS = [  # geojson, feature class, geometry
    ('districts_scored.geojson', 'districts_scored', 'POLYGON'),
    ('site_catchments.geojson', 'site_catchments', 'POLYGON'),
    ('cyclone_tracks_64kt.geojson', 'cyclone_tracks_64kt', 'POLYLINE'),
    ('bay_shoreline.geojson', 'bay_shoreline', 'POLYLINE'),
    ('strategic_infrastructure.geojson', 'strategic_infrastructure', 'POINT'),
    ('entry_plot.geojson', 'entry_plot', 'POLYGON'),
    ('candidate_sites.geojson', 'candidate_sites', 'POINT'),
]

if not arcpy.Exists(GDB):
    arcpy.management.CreateFileGDB(HERE, os.path.basename(GDB))
for src, fc, geom in INPUTS:
    arcpy.conversion.JSONToFeatures(os.path.join(LAYERS, src), os.path.join(GDB, fc), geom)
    print('imported', fc, arcpy.management.GetCount(os.path.join(GDB, fc))[0])

# project: the open one when run inside Pro, otherwise the newest .aprx next to this script
try:
    aprx = arcpy.mp.ArcGISProject('CURRENT')
except Exception:
    cands = [os.path.join(HERE, f) for f in os.listdir(HERE) if f.lower().endswith('.aprx')]
    if not cands:
        sys.exit('Run inside ArcGIS Pro, or put a blank .aprx next to this script.')
    aprx = arcpy.mp.ArcGISProject(max(cands, key=os.path.getmtime))

for old in aprx.listMaps('Astha Site Study'):
    aprx.deleteItem(old)
m = aprx.createMap('Astha Site Study', 'MAP')
m.spatialReference = arcpy.SpatialReference(32646)  # WGS 84 / UTM 46N, the zone of Bangladesh
try:
    m.addBasemap('Light Gray Canvas')
except Exception:
    pass

# add bottom to top
lyr = {}
for src, fc, geom in INPUTS:
    lyr[fc] = m.addDataFromPath(os.path.join(GDB, fc))


def rgb(h, a=100):
    h = h.lstrip('#'); return {'RGB': [int(h[i:i + 2], 16) for i in (0, 2, 4)] + [a]}


try:  # districts: graduated colours on the total score, one blue hue
    sym = lyr['districts_scored'].symbology
    sym.updateRenderer('GraduatedColorsRenderer')
    sym.renderer.classificationField = 'score'
    sym.renderer.breakCount = 6
    sym.renderer.colorRamp = aprx.listColorRamps('Blues (6 Classes)')[0]
    for b in sym.renderer.classBreaks:
        b.symbol.outlineColor = rgb('#ffffff'); b.symbol.outlineWidth = 0.5
    lyr['districts_scored'].symbology = sym
    lyr['districts_scored'].name = 'District score (stage 1)'
except Exception as e:
    print('district symbology left at default:', e)

try:  # cyclone tracks: graduated by wind on each 12-hour leg
    sym = lyr['cyclone_tracks_64kt'].symbology
    sym.updateRenderer('GraduatedColorsRenderer')
    sym.renderer.classificationField = 'wind_kt'
    sym.renderer.breakCount = 4
    sym.renderer.colorRamp = aprx.listColorRamps('Oranges (5 Classes)')[0]
    for b in sym.renderer.classBreaks:
        b.symbol.width = 2
    lyr['cyclone_tracks_64kt'].symbology = sym
    lyr['cyclone_tracks_64kt'].name = 'Cyclone tracks 64 kt+ (IBTrACS 1970-2024)'
except Exception as e:
    print('track symbology left at default:', e)

try:  # sites: Astha in red, the others in dark grey, labelled with rank
    sym = lyr['candidate_sites'].symbology
    sym.updateRenderer('UniqueValueRenderer')
    sym.renderer.fields = ['id']
    for grp in sym.renderer.groups:
        for it in grp.items:
            astha = it.values[0][0] == 'S1'
            it.symbol.color = rgb('#d7301f' if astha else '#252525')
            it.symbol.size = 14 if astha else 9
            it.symbol.outlineColor = rgb('#ffffff')
    lyr['candidate_sites'].symbology = sym
    lyr['candidate_sites'].name = 'Candidate sites (stage 2)'
    lb = lyr['candidate_sites'].listLabelClasses()[0]
    lb.expression = '$feature.name + " (" + $feature.rank + ")"'
    lyr['candidate_sites'].showLabels = True
except Exception as e:
    print('site symbology left at default:', e)

for k, colour, name in [('bay_shoreline', '#1f78b4', 'Bay of Bengal shoreline'), ('strategic_infrastructure', '#33a02c', 'Seaports, airports, EPZs')]:
    try:
        sym = lyr[k].symbology; sym.renderer.symbol.color = rgb(colour); lyr[k].symbology = sym; lyr[k].name = name
    except Exception as e:
        print(k, 'symbology left at default:', e)
try:
    sym = lyr['site_catchments'].symbology
    sym.renderer.symbol.color = rgb('#08519c', 20); sym.renderer.symbol.outlineColor = rgb('#08519c')
    lyr['site_catchments'].symbology = sym; lyr['site_catchments'].name = 'Site catchments (2 km walk; within 3 km of the Bay)'
except Exception as e:
    print('catchment symbology left at default:', e)

aprx.save()
arcpy.management.PackageMap(m, MPKX, convert_data='PRESERVE', reference_all_data='NOT_REFERENCED', version='CURRENT',
                            summary='Astha (HSEA26-3N2AH3): two-stage site study, 64 districts then nine coastal sites; South Halishahar, Chattogram.',
                            tags='Astha, HSEA26, cyclone shelter, site selection, Bangladesh, Chattogram')
print('packaged', MPKX)
