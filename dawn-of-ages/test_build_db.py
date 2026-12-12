"""Tests for build_db.py and build_html.py (run: python3 -m pytest)."""
import sqlite3

import build_db as b
import build_html

SLOTS = b.load_items()
WIKI = b.load_items(unique_path=None)
# 14 armors with a left hand (wiki 11 + 3 unique), 10 shields + 4 off-hands, 20 one-hand, 38 two-hand weapons;
# Togakure Armor (Infiltration) takes no left hand: 20 one-hand weapons with a free hand + 38 two-hand.
COMBO_COUNT = 14 * (10 + 4) * 20 + 14 * 38 + 20 + 38
WIKI_COMBO_COUNT = 11 * (9 + 3) * 17 + 11 * 32


def by_name(slot: str, name: str) -> dict:
    return next(i for i in SLOTS[slot] if i["name"] == name)


def any_item(name: str) -> dict:
    return next(i for items in SLOTS.values() for i in items if i["name"] == name)


def combo(armor: str, left: str | None, weapon: str, two_hand: bool = False) -> b.Combo:
    left_item = b.EMPTY_HAND if left is None else next(
        i for i in SLOTS["shield"] + SLOTS["offhand"] if i["name"] == left)
    return b.Combo(by_name("armor", armor), left_item, by_name("weapon2h" if two_hand else "weapon", weapon))


def test_loads_all_wiki_items():
    counts = {k: len(v) for k, v in WIKI.items()}
    assert counts == {"armor": 11, "shield": 9, "offhand": 3, "weapon": 17, "weapon2h": 32,
                      "support": 6}


def test_loads_unique_items_from_screenshots():
    unique = {k: [i["name"] for i in v if b.is_unique(i)] for k, v in SLOTS.items()}
    assert {k: len(v) for k, v in unique.items()} == {"armor": 4, "shield": 1, "offhand": 1, "weapon": 3,
                                                       "weapon2h": 6, "support": 0}
    assert "Trident de Montserrat" in unique["offhand"] and "Katana" in unique["weapon2h"]


def test_unique_perks_are_always_active():
    c = b.Combo(any_item("Gaya Armor"), any_item("Tower Shield"), any_item("Tizona"))
    names = b.perks(c, mythic=False)
    assert {"Iron Fortress", "Defence Tower", "Suppression", "Fortified", "Guarded", "Lucky Strike"} <= set(names)


def test_rolled_stat_perks_change_stats():
    gaya = b.Combo(any_item("Gaya Armor"), any_item("Tower Shield"), any_item("Tizona"))
    blunt, slash, thrust = b.armor_by_type(gaya)
    assert blunt == 454 + 182
    assert slash == (555 + 186) * 1.28 and thrust == (795 + 392) * 1.28   # Guarded, Fortified


def test_infiltration_armor_never_gets_a_left_hand():
    rows = [r for r in b.score_all(SLOTS, mythic=True) if r["armor"] == "Togakure Armor"]
    assert len(rows) == 20 + 38
    assert {r["hands"] for r in rows} == {"1 mano", "2 mani"}


def test_in_game_dps_is_used_for_unique_weapons():
    assert b.weapon_dps(any_item("Holy Grenade")) == 984
    assert b.weapon_dps(any_item("Tizona")) == 717


def test_bows_and_firearms_are_included():
    subtypes = {i["subtype"] for i in SLOTS["weapon2h"]}
    assert {"Arco", "Arma da fuoco", "Balestra", "Granata"} <= subtypes


def test_every_combination_is_ranked_once():
    rows = b.score_all(SLOTS, mythic=False)
    assert len(rows) == COMBO_COUNT
    assert len(b.score_all(WIKI, mythic=False)) == WIKI_COMBO_COUNT
    assert [r["rank"] for r in rows] == list(range(1, len(rows) + 1))
    assert len({(r["armor"], r["shield"], r["weapon"]) for r in rows}) == COMBO_COUNT


def test_required_attributes_is_union_of_items_in_fixed_order():
    c = combo("Plate Armor", "Pavise Shield", "Cutlass")
    assert b.required_attributes(c) == ["STR", "AGI", "END", "INT"]
    assert b.item_attributes(c) == "Plate Armor: STR, END | Pavise Shield: STR, END | Cutlass: STR, AGI, INT"


def test_plate_armor_survives_better_than_lamellar():
    assert b.survival(combo("Plate Armor", "Kite Shield", "Mace"), False) > \
        b.survival(combo("Lamellar Armor", "Kite Shield", "Mace"), False)


def test_bulwark_adds_block_only_in_mythic_mode():
    c = combo("Plate Armor", "Pavise Shield", "Mace")
    assert (b.block_chance(c, mythic=False), b.block_chance(c, mythic=True)) == (15, 40)


def test_parry_of_off_hand_and_two_hand_weapons_counts_as_block():
    assert b.block_chance(combo("Plate Armor", "Parrying Dagger", "Mace"), False) == 38
    assert b.block_chance(combo("Plate Armor", None, "Claymore", two_hand=True), False) == 20


def test_notch_requires_melee_thrust_weapon():
    assert b.notch_active(combo("Plate Armor", "Bouche Shield", "Battle Spear"))
    assert not b.notch_active(combo("Plate Armor", "Bouche Shield", "Mace"))


def test_scores_are_percentages_of_best_combo():
    rows = b.score_all(SLOTS, mythic=True)
    assert max(r["survival_score"] for r in rows) == 100.0
    assert max(r["offense_score"] for r in rows) == 100.0
    assert all(0 <= r["survival_score"] <= 100 and 0 <= r["offense_score"] <= 100 for r in rows)


def test_sqlite_contains_items_and_rankings(tmp_path):
    path = tmp_path / "t.sqlite"
    b.write_sqlite(path, SLOTS, {"combos_legendary": b.score_all(SLOTS, mythic=False)})
    with sqlite3.connect(path) as db:
        assert db.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 78 + 15
        assert db.execute("SELECT COUNT(*) FROM combos_legendary").fetchone()[0] == COMBO_COUNT


def test_html_page_embeds_mythic_rows():
    rows = build_html.build_rows(SLOTS)
    page = build_html.render(rows, build_html.perk_glossary(SLOTS))
    assert "__DATA__" not in page and "__COUNT__" not in page
    assert rows[0]["shield"] == "Tower Shield" and rows[0]["uniq"] == "Con oggetti unici"
    best_wiki = next(r for r in rows if r["uniq"] == "Solo oggetti del wiki")
    assert best_wiki["shield"] == "Pavise Shield" and "Bulwark" in best_wiki["mythic_perks"]


def test_dual_wield_adds_off_hand_damage():
    dual = combo("Plate Armor", "Stiletto", "Mace")
    assert b.hands(dual) == "Doppia arma"
    mace_apm = by_name("weapon", "Mace")["stats"]["Attack per Minute"]
    assert b.offhand_dps(dual) == 333 * b.OFFHAND_ATTACK_SHARE * mace_apm / 60
    assert b.offhand_dps(combo("Plate Armor", "Javelin", "Mace")) == 860 * 3 / b.THROW_WINDOW_S
    assert b.offhand_dps(combo("Plate Armor", "Pavise Shield", "Mace")) == 0


def test_formation_units_exist_in_database():
    import build_formation

    data = build_formation.resolve(SLOTS)
    assert len(data["units"]) == 11 and len(data["variants"]) == 5
    assert "__" not in build_formation.render(data).split("<main>")[1]


def test_troop_reduction_scales_unit_scores():
    pavise = combo("Plate Armor", "Pavise Shield", "Mace")   # -1 -2 -1 soldiers
    assert b.troop_reduction(pavise) == -4
    assert b.troop_factor(pavise, base_size=20) == 16 / 20
    assert b.troop_factor(pavise, base_size=3) == 1 / 3                 # at least one soldier left
    rows = {(r["armor"], r["shield"], r["weapon"]): r for r in b.score_all(SLOTS, mythic=True)}
    full = rows[("Gaya Armor", "Tower Shield", "Tizona")]
    assert full["troop_reduction"] == 0 and full["troops"] == b.BASE_TROOP_SIZE
    row = rows[("Plate Armor", "Pavise Shield", "Mace")]
    assert row["troops"] == b.BASE_TROOP_SIZE - 4
    assert row["survival_score"] < row["survival_base"]


def test_mythic_morning_star_enormous_keeps_armor_and_shield_soldiers():
    c = combo("Plate Armor", "Pavise Shield", "Morning Star")   # -1 armor, -2 shield, -2 weapon
    assert b.troop_reduction(c, mythic=False) == -5
    assert b.troop_reduction(c, mythic=True) == -2               # Enormous: armor and shield take no soldiers
    dual = combo("Plate Armor", "Stiletto", "Morning Star")       # off-hand weapon still counts
    assert b.troop_reduction(dual, mythic=True) == -2 + by_name("offhand", "Stiletto")["stats"]["Troop Reduction"]
    assert "Enormous" in b.perks(c, mythic=True)
