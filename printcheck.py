"""Mesh export and the no-support check."""
import math

import cadquery as cq
import numpy as np
import trimesh


def to_mesh(wp: cq.Workplane) -> trimesh.Trimesh:
    shape = wp.val() if len(wp.vals()) == 1 else cq.Compound.makeCompound(wp.vals())
    verts, tris = shape.tessellate(0.01, 0.1)
    mesh = trimesh.Trimesh(np.array([v.toTuple() for v in verts]), np.array(tris), process=True)
    mesh.merge_vertices()
    return mesh


def overhang_area_mm2(mesh: trimesh.Trimesh, min_deg: float = 43.0, bed_eps: float = 0.05) -> float:
    """Area of faces facing down more steeply than `min_deg` from vertical allows, off the bed."""
    down = mesh.face_normals[:, 2] < -math.cos(math.radians(min_deg))
    off_bed = mesh.triangles_center[:, 2] > mesh.bounds[0][2] + bed_eps
    return float(mesh.area_faces[down & off_bed].sum())
