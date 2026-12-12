"""Build a ranked database of tank combos for Dawn of Ages, from the item stats in items.json:
heavy armor + shield + one-hand weapon, and heavy armor + two-hand melee weapon (no shield).

Usage:  python3 build_db.py
  -> writes tank_combos.sqlite, tank_combos_legendary.csv, tank_combos_mythic.csv

Scoring model (estimate, see README.md):
  Survival = Defense x Block x Resistance x Evasion x perk factors
  Offense  = Damage/s x Precision x Crit x perk factors
  TankScore = 70% Survival + 30% Offense (each normalised so the best combo = 100)
"""
from __future__ import annotations

import csv
import itertools
import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).parent
DAMAGE_TYPES = ("Blunt Armor", "Slash Armor", "Thrust Armor")
TANK_ATTRIBUTES = {"STR", "END"}

SURVIVAL_WEIGHT = 0.70
OFFENSE_WEIGHT = 0.30
AVG_ARMOR_WEIGHT = 0.75          # rest goes to the weakest damage type
MAX_BLOCK = 0.75                 # cap so 1/(1-block) stays sane
EVASION_FACTOR = 0.5             # 1 evasion point ~ 0.5% survival
HEAVY_RESISTANCE = 1.30          # "Heavy" perk: +30% resistance
HEAVY_ATTACK_SPEED = 0.90        # "Heavy" perk: -10% attack speed
NOTCH_BONUS = 1.20               # Bouche "Notch": +20% precision & resistance with thrust weapon
CRIT_VALUE = 0.5                 # 1% crit ~ 0.5% damage
ARMOR_PIERCING_VALUE = 0.5       # 1% armor piercing ~ 0.5% damage

# Two-hand weapons leave the off hand empty: this stands in for the shield.
NO_SHIELD = {"name": "— (due mani)", "type": "Nessuno", "perk": None, "mythic_perk": None, "stats": {}}

# Legendary perk effects, expressed as multipliers (rough, documented estimates).
SURVIVAL_PERKS = {
    "Tanky": 1.03,                # 25% chance +30% armor for 1.1s, 3s CD
    "Lantern Flare": 1.15,        # targeted enemy -40% precision
}
OFFENSE_PERKS = {
    "Stun": 1.10, "Anti Shield": 1.08, "Armor Breaking": 1.08, "Bleeding": 1.08,
    "Sword Dance": 1.08, "Dash": 1.03, "Counter Attack": 1.03,
    "Crippling": 1.08, "Bodkin Point": 1.08, "Interference": 1.08,
    "No Mercy": 1.0,              # +400% only vs stunned units: needs another stun source
}
# Mythic (extra) perk effects.
MYTHIC_BLOCK_BONUS = {"Bulwark": 25, "Missile Cover": 10}
MYTHIC_SURVIVAL = {
    "Slow but Steady": 1.25,      # +150% resistance, but only for the first 22s
    "Rainproof": 1.10,            # -30% ranged damage (~1/3 of incoming)
    "Blood Armor": 1.10,          # +20% DR after kills, stacks x2
    "Recovery": 1.05,             # +40% healing received
}
MYTHIC_OFFENSE = {
    "Paralyze": 1.06, "Bong Bong": 1.05, "Reckless Swing": 1.04, "Shield Rush": 1.04,
    "Killing Spree": 1.08, "Highland Momentum": 1.04, "Merciless": 1.10,
}


@dataclass(frozen=True)
class Combo:
    armor: dict
    shield: dict
    weapon: dict

    @property
    def items(self) -> tuple[dict, dict, dict]:
        return (self.armor, self.shield, self.weapon)


def load_items(path: Path = HERE / "items.json") -> dict[str, list[dict]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    slots: dict[str, list[dict]] = {"armor": [], "shield": [], "weapon": [], "weapon2h": []}
    for item in data["items"]:
        slots[item["slot"]].append(item)
    if not all(slots.values()):
        raise ValueError("items.json must contain armors, shields, one-hand and two-hand weapons")
    return slots


def stat(item: dict, key: str) -> float:
    value = item["stats"].get(key, 0)
    return value if isinstance(value, (int, float)) else 0


def total(combo: Combo, key: str) -> float:
    return sum(stat(i, key) for i in combo.items)


def perks(combo: Combo, mythic: bool) -> list[str]:
    names = [i["perk"] for i in combo.items if i["perk"]]
    if mythic:
        names += [i["mythic_perk"] for i in combo.items if i["mythic_perk"]]
    return names


def notch_active(combo: Combo) -> bool:
    return combo.shield["perk"] == "Notch" and combo.weapon["type"] == "Thrust"


def resistance(combo: Combo) -> float:
    res = total(combo, "Resistance")
    if combo.armor["perk"] == "Heavy":
        res *= HEAVY_RESISTANCE
    if notch_active(combo):
        res *= NOTCH_BONUS
    return res


def block_chance(combo: Combo, mythic: bool) -> float:
    block = stat(combo.shield, "Block Chance(%)") + stat(combo.weapon, "Parry Chance(%)")
    if mythic:
        block += MYTHIC_BLOCK_BONUS.get(combo.shield["mythic_perk"] or "", 0)
    return block


def armor_by_type(combo: Combo) -> list[float]:
    return [stat(combo.armor, t) + stat(combo.shield, t) for t in DAMAGE_TYPES]


def defense(combo: Combo) -> float:
    per_type = armor_by_type(combo)
    return AVG_ARMOR_WEIGHT * sum(per_type) / 3 + (1 - AVG_ARMOR_WEIGHT) * min(per_type)


def survival(combo: Combo, mythic: bool) -> float:
    block = min(block_chance(combo, mythic) / 100, MAX_BLOCK)
    value = defense(combo) / (1 - block)
    value *= 1 + resistance(combo) / 100
    value *= 1 + EVASION_FACTOR * total(combo, "Evasion") / 100
    for name in perks(combo, mythic):
        value *= SURVIVAL_PERKS.get(name, 1.0) * MYTHIC_SURVIVAL.get(name, 1.0)
    return value


def offense(combo: Combo, mythic: bool) -> float:
    weapon = combo.weapon
    attacks_per_second = stat(weapon, "Attack per Minute") / 60
    if combo.armor["perk"] == "Heavy":
        attacks_per_second *= HEAVY_ATTACK_SPEED
    precision = total(combo, "Precision")
    value = stat(weapon, "Damage") * attacks_per_second
    value *= (1 + precision / 100) * (NOTCH_BONUS if notch_active(combo) else 1)
    value *= 1 + CRIT_VALUE * total(combo, "Crit Chance") / 100
    value *= 1 + ARMOR_PIERCING_VALUE * stat(weapon, "Armor Piercing(%)") / 100
    if combo.shield["perk"] == "Deflect":
        value *= 1 + 0.5 * block_chance(combo, mythic) / 100
    for name in perks(combo, mythic):
        value *= OFFENSE_PERKS.get(name, 1.0) * MYTHIC_OFFENSE.get(name, 1.0)
    return value


def attribute_fit(combo: Combo) -> str:
    """How many of the weapon's required attributes match a STR/END tank build."""
    req = combo.weapon["required_attributes"]
    return f"{sum(a in TANK_ATTRIBUTES for a in req)}/{len(req)}"


def combo_row(combo: Combo, surv_n: float, off_n: float, mythic: bool) -> dict:
    blunt, slash, thrust = armor_by_type(combo)
    return {
        "armor": combo.armor["name"], "shield": combo.shield["name"], "shield_class": combo.shield["type"],
        "hands": "2 mani" if combo.shield is NO_SHIELD else "1 mano + scudo",
        "weapon": combo.weapon["name"], "weapon_class": combo.weapon["category"],
        "damage_type": combo.weapon["type"],
        "tank_score": round(SURVIVAL_WEIGHT * surv_n + OFFENSE_WEIGHT * off_n, 1),
        "survival_score": round(surv_n, 1), "offense_score": round(off_n, 1),
        "blunt_armor": blunt, "slash_armor": slash, "thrust_armor": thrust,
        "block_pct": block_chance(combo, mythic), "resistance": round(resistance(combo), 1),
        "evasion": total(combo, "Evasion"), "precision": total(combo, "Precision"),
        "weapon_dps": round(stat(combo.weapon, "Damage") * stat(combo.weapon, "Attack per Minute") / 60, 1),
        "weight": total(combo, "Weight"), "str_end_fit": attribute_fit(combo),
        "perks": ", ".join(perks(combo, mythic)),
    }


def score_all(slots: dict[str, list[dict]], mythic: bool) -> list[dict]:
    combos = [Combo(*c) for c in itertools.product(slots["armor"], slots["shield"], slots["weapon"])]
    combos += [Combo(a, NO_SHIELD, w) for a, w in itertools.product(slots["armor"], slots["weapon2h"])]
    raw = [(c, survival(c, mythic), offense(c, mythic)) for c in combos]
    best_surv = max(r[1] for r in raw)
    best_off = max(r[2] for r in raw)
    rows = [combo_row(c, 100 * s / best_surv, 100 * o / best_off, mythic) for c, s, o in raw]
    rows.sort(key=lambda r: (-r["tank_score"], -r["survival_score"]))
    return [{"rank": rank, **row} for rank, row in enumerate(rows, 1)]


def write_sqlite(path: Path, slots: dict[str, list[dict]], rankings: dict[str, list[dict]]) -> None:
    path.unlink(missing_ok=True)
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE items (slot TEXT, name TEXT, category TEXT, type TEXT, epoch TEXT,"
                   " required_attributes TEXT, perk TEXT, perk_description TEXT, mythic_perk TEXT,"
                   " mythic_perk_description TEXT, stats_json TEXT)")
        db.executemany("INSERT INTO items VALUES (?,?,?,?,?,?,?,?,?,?,?)", [
            (i["slot"], i["name"], i["category"], i["type"], i["epoch"], ",".join(i["required_attributes"]),
             i["perk"], i["perk_description"], i["mythic_perk"], i["mythic_perk_description"],
             json.dumps(i["stats"]))
            for items in slots.values() for i in items])
        for table, rows in rankings.items():
            cols = list(rows[0].keys())
            db.execute(f"CREATE TABLE {table} ({', '.join(cols)})")
            db.executemany(f"INSERT INTO {table} VALUES ({', '.join('?' * len(cols))})",
                           [tuple(r[c] for c in cols) for r in rows])


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    slots = load_items()
    rankings = {"combos_legendary": score_all(slots, mythic=False),
                "combos_mythic": score_all(slots, mythic=True)}
    write_sqlite(HERE / "tank_combos.sqlite", slots, rankings)
    write_csv(HERE / "tank_combos_legendary.csv", rankings["combos_legendary"])
    write_csv(HERE / "tank_combos_mythic.csv", rankings["combos_mythic"])
    for name, rows in rankings.items():
        print(f"== {name}: {len(rows)} combo ==")
        for r in rows[:15]:
            print(f"{r['rank']:>3}. {r['tank_score']:5.1f}  {r['armor']} + {r['shield']} + {r['weapon']}"
                  f"  (surv {r['survival_score']}, off {r['offense_score']}, fit {r['str_end_fit']},"
                  f" block {r['block_pct']}, res {r['resistance']})")


if __name__ == "__main__":
    main()
