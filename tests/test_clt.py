import math

from susdesign import clt, inputs

MAT = inputs.materials()["cfrp_ud_t700"]


def test_all_zero_plies_give_fibre_modulus():
    # A stack of 0 degree plies is as stiff as the ply along the fibres (E1).
    assert math.isclose(clt.axial_modulus(MAT, [0] * 4), MAT["e1_gpa"] * 1e3, rel_tol=1e-6)


def test_all_ninety_plies_give_transverse_modulus():
    assert math.isclose(clt.axial_modulus(MAT, [90] * 4), MAT["e2_gpa"] * 1e3, rel_tol=1e-6)


def test_plus_minus_45_hand_calc():
    # A +/-45 laminate is much softer along the axis than the fibres, but stiffer than 90s.
    e = clt.axial_modulus(MAT, [45, -45, -45, 45])
    assert MAT["e2_gpa"] * 1e3 < e < 0.25 * MAT["e1_gpa"] * 1e3
    # +/-45 is the stiffest layup in shear
    assert clt.shear_modulus(MAT, [45, -45, -45, 45]) > clt.shear_modulus(MAT, [0] * 4)


def test_more_zero_plies_raise_axial_modulus():
    base = [45, -45]
    e = [clt.axial_modulus(MAT, base + [0] * n + base[::-1]) for n in (2, 4, 8)]
    assert e[0] < e[1] < e[2]
