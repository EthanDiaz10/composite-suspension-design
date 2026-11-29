"""Classical lamination theory (CLT): stiffness of a stack of unidirectional plies.

Only what the trade study and D2 need: the in-plane (membrane) stiffness matrix A and
the effective axial modulus Ex of a symmetric, balanced laminate. For a thin-walled
tube loaded along its axis, Ex is the modulus to use in EA/L and in Euler buckling.

Angles are in degrees from the tube axis (0 = along the tube).
"""
from __future__ import annotations

import numpy as np


def ply_q(mat: dict) -> np.ndarray:
    """Reduced stiffness matrix Q of one ply in its own axes (MPa)."""
    e1 = mat["e1_gpa"] * 1e3
    e2 = mat["e2_gpa"] * 1e3
    g12 = mat["g12_gpa"] * 1e3
    v12 = mat["nu12"]
    v21 = v12 * e2 / e1
    d = 1 - v12 * v21
    return np.array([[e1 / d, v12 * e2 / d, 0.0],
                     [v12 * e2 / d, e2 / d, 0.0],
                     [0.0, 0.0, g12]])


def q_bar(q: np.ndarray, angle_deg: float) -> np.ndarray:
    """Ply stiffness rotated into the laminate axes."""
    t = np.radians(angle_deg)
    c, s = np.cos(t), np.sin(t)
    # Stress transformation (Reuter matrix handles the engineering shear strain).
    tr = np.array([[c * c, s * s, 2 * c * s],
                   [s * s, c * c, -2 * c * s],
                   [-c * s, c * s, c * c - s * s]])
    r = np.diag([1.0, 1.0, 2.0])
    return np.linalg.inv(tr) @ q @ r @ tr @ np.linalg.inv(r)


def a_matrix(mat: dict, angles: list[float]) -> np.ndarray:
    """Membrane stiffness A (N/mm) of the stack, each ply mat['ply_thickness_mm'] thick."""
    q = ply_q(mat)
    t = mat["ply_thickness_mm"]
    return sum(q_bar(q, a) * t for a in angles)


def thickness(mat: dict, angles: list[float]) -> float:
    return len(angles) * mat["ply_thickness_mm"]


def axial_modulus(mat: dict, angles: list[float]) -> float:
    """Effective laminate modulus along the 0 degree direction, Ex (MPa)."""
    a_inv = np.linalg.inv(a_matrix(mat, angles))
    return 1.0 / (a_inv[0, 0] * thickness(mat, angles))


def shear_modulus(mat: dict, angles: list[float]) -> float:
    """Effective in-plane shear modulus Gxy (MPa): sets the tube's torsional stiffness."""
    a_inv = np.linalg.inv(a_matrix(mat, angles))
    return 1.0 / (a_inv[2, 2] * thickness(mat, angles))
