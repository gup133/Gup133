"""Tests for build_db.py (run: python3 -m pytest test_build_db.py)."""
import sqlite3

import build_db as b

SLOTS = b.load_items()


def by_name(slot: str, name: str) -> dict:
    return next(i for i in SLOTS[slot] if i["name"] == name)


def test_loads_all_wiki_items():
    counts = tuple(len(SLOTS[k]) for k in ("armor", "shield", "weapon", "weapon2h"))
    assert counts == (3, 9, 17, 19)


def test_every_combination_is_ranked_once():
    rows = b.score_all(SLOTS, mythic=False)
    assert len(rows) == 3 * 9 * 17 + 3 * 19
    assert [r["rank"] for r in rows] == list(range(1, len(rows) + 1))
    assert rows[0]["tank_score"] >= rows[-1]["tank_score"]


def test_plate_armor_survives_better_than_lamellar():
    shield, weapon = by_name("shield", "Kite Shield"), by_name("weapon", "Mace")
    plate = b.Combo(by_name("armor", "Plate Armor"), shield, weapon)
    lamellar = b.Combo(by_name("armor", "Lamellar Armor"), shield, weapon)
    assert b.survival(plate, mythic=False) > b.survival(lamellar, mythic=False)


def test_bulwark_adds_block_only_in_mythic_mode():
    combo = b.Combo(by_name("armor", "Plate Armor"), by_name("shield", "Pavise Shield"), by_name("weapon", "Mace"))
    assert b.block_chance(combo, mythic=False) == 15
    assert b.block_chance(combo, mythic=True) == 40


def test_notch_requires_thrust_weapon():
    armor, bouche = by_name("armor", "Plate Armor"), by_name("shield", "Bouche Shield")
    assert b.notch_active(b.Combo(armor, bouche, by_name("weapon", "Battle Spear")))
    assert not b.notch_active(b.Combo(armor, bouche, by_name("weapon", "Mace")))


def test_sqlite_contains_items_and_rankings(tmp_path):
    rankings = {"combos_legendary": b.score_all(SLOTS, mythic=False)}
    path = tmp_path / "t.sqlite"
    b.write_sqlite(path, SLOTS, rankings)
    with sqlite3.connect(path) as db:
        assert db.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 48
        assert db.execute("SELECT COUNT(*) FROM combos_legendary").fetchone()[0] == 516


def test_html_ranking_uses_mythic_perks():
    import build_html

    rows = build_html.build_rows(SLOTS)
    page = build_html.render(rows, build_html.perk_glossary(SLOTS))
    assert "__DATA__" not in page and "__COUNT__" not in page
    assert rows[0]["armor"] == "Plate Armor" and rows[0]["shield"] == "Pavise Shield"
    assert "Bulwark" in rows[0]["mythic_perks"]


def test_two_hand_weapons_have_no_shield_and_use_parry():
    claymore = by_name("weapon2h", "Claymore")
    combo = b.Combo(by_name("armor", "Plate Armor"), b.NO_SHIELD, claymore)
    assert b.block_chance(combo, mythic=True) == claymore["stats"]["Parry Chance(%)"]
    assert b.perks(combo, mythic=False) == ["Heavy", "Bleeding"]
    rows = b.score_all(SLOTS, mythic=True)
    assert sum(r["hands"] == "2 mani" for r in rows) == 3 * 19
