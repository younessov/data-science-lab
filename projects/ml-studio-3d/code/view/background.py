"""
Décor 3D d'arrière-plan (esthétique / UX), assorti à la palette claire
de l'application. Génère un cube filaire et des particules flottantes
procéduralement, sans dépendre de modèles externes.
"""

import random
from panda3d.core import LineSegs, NodePath, GeomVertexFormat, GeomVertexData
from panda3d.core import Geom, GeomPoints, GeomVertexWriter, GeomNode


def make_wireframe_cube(size=6, color=(0.580, 0.820, 0.745, 1)):
    """Cube filaire ton Pearl Aqua, discret sur fond clair."""
    ls = LineSegs()
    ls.setThickness(1.3)
    ls.setColor(*color)
    s = size
    corners = [
        (-s, -s, -s), (s, -s, -s), (s, s, -s), (-s, s, -s),
        (-s, -s, s), (s, -s, s), (s, s, s), (-s, s, s),
    ]
    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7),
    ]
    for a, b in edges:
        ls.moveTo(*corners[a])
        ls.drawTo(*corners[b])
    return NodePath(ls.create())


def make_floating_particles(n_points=150, spread=55, color=(0.616, 0.710, 0.698, 1)):
    """Nuage de points ton Ash Grey : effet 'particules' discret plutôt
    qu'un champ d'étoiles, plus cohérent avec un thème clair."""
    fmt = GeomVertexFormat.getV3()
    vdata = GeomVertexData("particles", fmt, Geom.UHStatic)
    vdata.setNumRows(n_points)
    vertex = GeomVertexWriter(vdata, "vertex")

    for _ in range(n_points):
        vertex.addData3(
            random.uniform(-spread, spread),
            random.uniform(20, spread * 2),
            random.uniform(-spread, spread),
        )

    points = GeomPoints(Geom.UHStatic)
    points.addConsecutiveVertices(0, n_points)
    points.closePrimitive()

    geom = Geom(vdata)
    geom.addPrimitive(points)
    node = GeomNode("floating_particles")
    node.addGeom(geom)

    np = NodePath(node)
    np.setColor(*color)
    np.setRenderModeThickness(2.5)
    return np
