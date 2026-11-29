from susdesign import inputs, trade


def test_every_sized_link_meets_the_brief(tmp_path):
    result = trade.run(tmp_path)
    for concept, rows in result["links"].items():
        for r in rows:
            assert r["strength_sf"] >= 1.0, (concept, r["link"])
            assert r["buckling_sf"] >= 1.0, (concept, r["link"])
            assert r["stiffness_ratio"] >= trade.PASS, (concept, r["link"])
    assert (tmp_path / "trade_study.png").exists()


def test_steel_baseline_is_todays_tubes(tmp_path):
    result = trade.run(tmp_path)
    for link, row in zip(inputs.links(), result["links"]["steel"]):
        assert (row["od_mm"], row["wall_mm"]) == (link.od_mm, link.wall_mm)


def test_carbon_is_lightest_and_aluminium_saves_nothing_at_equal_stiffness(tmp_path):
    m = trade.run(tmp_path)["car_link_mass_kg"]
    assert m["cfrp_tube"] == min(m.values())
    # At equal axial stiffness, mass goes with density / modulus: steel, aluminium and
    # titanium are all about the same, which is why only carbon saves real mass.
    assert abs(m["aluminium"] - m["steel"]) / m["steel"] < 0.15


def test_break_even_is_consistent():
    cfg = inputs.load_json(inputs.DATA / "trade_study.json")
    mats, req = inputs.materials(), inputs.requirements()
    mass = trade.car_mass_kg(trade.size_all(cfg, mats, req))
    be = trade.break_even_mass_weight(cfg, mass, "cfrp_tube", "steel")
    assert be is not None
    s = trade.weighted_scores(cfg, mass, be)
    assert s["cfrp_tube"] >= s["steel"]
