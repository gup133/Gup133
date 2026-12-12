"""Turn the parsed wiki tables (tables.json from parse_wikitext.py) into items.json.

Usage:  python3 tools/extract_items.py tables.json items.json
"""
from __future__ import annotations

import json
import sys

SOURCE = "https://dawn-of-ages.fandom.com/wiki/Item_List"
SLOTS = {
    "One Hand(Right Hand) - Swords": "weapon", "One Hand(Right Hand) - Maces": "weapon",
    "One Hand(Right Hand) - Axes": "weapon", "One Hand(Right Hand) - Spears": "weapon",
    "Two Hand - Swords": "weapon2h", "Two Hand - Maces": "weapon2h", "Two Hand - Axes": "weapon2h",
    "Two Hand - Spears": "weapon2h", "Two Hand - Ranged": "weapon2h", "Two Hand - Support": "support",
    "Off Hand(Left Hand) - Ranged/Sword": "offhand",
    "Off Hand(Left Hand) - Light Shields": "shield", "Off Hand(Left Hand) - Medium Shields": "shield",
    "Off Hand(Left Hand) - Heavy Shields": "shield",
    "Armor - Light": "armor", "Armor - Medium": "armor", "Armors - Heavy": "armor",
}
# The wiki header of these tables has fewer columns than the rows: corrected value columns.
FIXED_COLUMNS = {
    "Two Hand - Swords": ["Damage", "Charge DMG(%)", "Attack per Minute", "Range(M)", "Area Chance(%)", "Precision",
                          "Evasion", "Crit DMG(%)", "Crit Chance", "Parry Chance(%)", "Resistance",
                          "Troop Reduction", "Weight", "Evolution"],
    "Two Hand - Spears": ["Damage", "Charge DMG(%)", "Attack per Minute", "Range(M)", "Area Chance(%)", "Precision",
                          "Unlabeled", "Crit DMG(%)", "Troop Reduction", "Weight", "Evolution"],
}
PERK_COLUMNS = ("Item Perk", "Perk Description", "Extra Perk(Mythic)", "Extra Perk Description")
RANGED_SUBTYPE = {
    "Holmegaard Bow": "Arco", "Recurve Bow": "Arco", "Reflex Bow": "Arco",
    "Chu Ko Nu": "Balestra", "Crossbow": "Balestra", "Arbalest": "Balestra", "Ballista": "Balestra",
    "Cannon": "Arma da fuoco", "Handgonne": "Arma da fuoco", "Arquebus": "Arma da fuoco",
    "Incendiary Grenade": "Granata", "Explosive Grenade": "Granata", "Firecracker": "Granata",
    "Javelin": "Giavellotto",
}


def number(value: str) -> float | int:
    value = value.strip()
    if value in ("/", ""):
        return 0
    return float(value) if "." in value else int(value)


def value_columns(table: dict) -> list[str]:
    if table["section"] in FIXED_COLUMNS:
        return FIXED_COLUMNS[table["section"]]
    header = table["header"]
    start = header.index("Required Attributes") + 1
    return [h for h in header[start:] if h not in PERK_COLUMNS]


def to_item(row: list[str], slot: str, columns: list[str]) -> dict:
    if slot == "support":
        # The support table rows have more cells than its header: keep the raw values, use only the perks.
        values, perk, columns = [], row[-4:], []
    else:
        values, perk = row[7:7 + len(columns)], row[7 + len(columns):]
    if len(perk) != 4:
        raise ValueError(f"{row[0]}: expected 4 perk cells, got {len(perk)}")
    clean = lambda s: None if s.strip() == "/" else s.replace("'''", "").strip()
    return {
        "slot": slot, "name": row[0], "category": row[1], "type": row[2], "epoch": row[3],
        "subtype": RANGED_SUBTYPE.get(row[0], row[1]),
        "required_attributes": [a for a in row[4:7] if a != "/"],
        "perk": clean(perk[0]), "perk_description": clean(perk[1]),
        "mythic_perk": clean(perk[2]), "mythic_perk_description": clean(perk[3]),
        "stats": {k: number(v) for k, v in zip(columns, values)},
    }


def main(tables_path: str, out_path: str) -> None:
    tables = json.load(open(tables_path, encoding="utf-8"))
    items = []
    for table in tables:
        slot = SLOTS.get(table["section"])
        if not slot:
            continue
        columns = value_columns(table)
        items += [to_item(r, slot, columns) for r in table["rows"] if r and r[0].strip()]
    data = {
        "source": SOURCE,
        "note": ("All stats are taken from the Epoch screen using Legendary items at level 5.9. "
                 "Two-hand sword and spear tables: the wiki header lacks columns present in the rows; "
                 "'Charge DMG(%)' was added (as in the one-hand tables) and the spear column the wiki does "
                 "not name is kept as 'Unlabeled'. Support items: the rows do not match the header, so only their "
                 "perks and attributes are kept. The wiki lists no stats for unique/commander items."),
        "retrieved": "2026-12-12",
        "items": items,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    counts = {}
    for i in items:
        counts[i["slot"]] = counts.get(i["slot"], 0) + 1
    print(counts)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
