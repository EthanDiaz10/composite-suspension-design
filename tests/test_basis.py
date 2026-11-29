import math

from susdesign import basis, inputs


def test_links_load():
    links = inputs.links()
    assert len(links) == 12
    assert {l.axle for l in links} == {"front", "rear"}


def test_steel_mass_hand_calc():
    # 19.05 x 1.65 mm 4130 tube, 400 mm long: A = 90.2 mm^2 -> 283 g
    link = inputs.Link("front", "x", 19.05, 1.65, 400.0, 1000.0, "a", 1000.0, "b")
    b = basis.brief(link, inputs.materials()["steel_4130"], inputs.requirements())
    assert math.isclose(link.area_mm2, 90.2, rel_tol=0.01)
    assert math.isclose(b.steel_tube_mass_g, 283, rel_tol=0.01)


def test_design_loads_use_safety_factor():
    req = dict(inputs.requirements(), safety_factor=2.0)
    link = inputs.links()[0]
    b = basis.brief(link, inputs.materials()["steel_4130"], req)
    assert math.isclose(b.design_compression_n, 2 * link.max_compression_n, rel_tol=1e-3)


def test_every_steel_link_passes_buckling(tmp_path):
    # Sanity check against suspension-kinematics, where every link passes buckling.
    for b in basis.run(tmp_path):
        assert b.required_ei_nmm2 < b.steel_ei_nmm2, b.name
    assert (tmp_path / "design_basis.md").exists()
