"""Holt den Schriftzug ARCADE aus dem Tinkercad-Export der Arcade Wall.

Der Schriftzug besteht aus einer U-Rinne: Rinnenwaende (5 mm hoch) und Rinnenboden (0,6 mm).
Fuer die Vorschau entstehen drei Dateien: Waende, Boden und ein Leuchtkoerper, der die Rinne fuellt.

Aufruf:  python3 schriftzug_extrahieren.py <tinker.obj der Wand> <Ausgabeordner>
Ausgabe: sign_walls.obj, sign_floor.obj, sign_glow.obj (X mittig, Y ab Unterkante, Z ab Rueckseite). Alle Masse in mm."""
import sys, os
import numpy as np, trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
if len(sys.argv) != 3: sys.exit(__doc__)
SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
scene = trimesh.load(SRC, process=False, group_material=False, split_object=True)

def pick(size, tol=0.6):
    """Koerper mit passender Groesse; der Export enthaelt den Schriftzug doppelt, wir nehmen den bei z = 0."""
    c = [g for g in scene.geometry.values() if np.all(np.abs((g.bounds[1]-g.bounds[0]) - size) < tol)]
    if not c: sys.exit(f'Kein Koerper mit Groesse {size} gefunden')
    return min(c, key=lambda g: abs(g.bounds[0][2])).copy()

walls, floor = pick(np.array([83.4, 21.3, 5.0])), pick(np.array([82.1, 20.0, 0.6]))
for g in (walls, floor): g.merge_vertices()
off = np.array([(walls.bounds[0][0]+walls.bounds[1][0])/2, walls.bounds[0][1], walls.bounds[0][2]])
walls.apply_translation(-off); floor.apply_translation(-off)

def footprint(g, z):
    """Grundriss der nach oben zeigenden Flaechen auf Hoehe z."""
    tris = [Polygon(g.vertices[f][:, :2]) for f, n in zip(g.faces, g.face_normals)
            if n[2] > 0.99 and np.allclose(g.vertices[f][:, 2], z, atol=0.02)]
    return unary_union([t for t in tris if t.area > 1e-9])

rinne = footprint(floor, 0.6)                       # Flaeche der Rinne = Weg der LED-Faeden
teile = list(getattr(rinne, 'geoms', [rinne]))
glow = trimesh.util.concatenate([trimesh.creation.extrude_polygon(p, height=3.6)
                                 for p in getattr(rinne.buffer(-0.15), 'geoms', [rinne.buffer(-0.15)]) if p.area > 0.05])
glow.apply_translation([0, 0, 0.6])
walls.export(os.path.join(OUT, 'sign_walls.obj')); floor.export(os.path.join(OUT, 'sign_floor.obj')); glow.export(os.path.join(OUT, 'sign_glow.obj'))
size = walls.bounds[1]-walls.bounds[0]
print(f'Schriftzug {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm, {len(teile)} Rinnenstuecke, Rinnenflaeche {rinne.area:.0f} mm2')
