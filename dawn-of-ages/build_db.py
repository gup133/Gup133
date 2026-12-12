"""Build a ranked database of equipment combos for Dawn of Ages, from the item stats in items.json.

Combos: armor (light, medium, heavy) + left hand (shield, or off-hand weapon = dual wield) + one-hand weapon,
        and armor + two-hand weapon (melee, bows, crossbows, firearms, grenades), left hand empty.

Usage:  python3 build_db.py
  -> writes tank_combos.sqlite, tank_combos_legendary.csv, tank_combos_mythic.csv

Scoring model (estimate, see README.md):
  Survival  = Defense x Block/Parry x Resistance x Evasion x Damage reduction x perk factors
  Offense   = Damage/s x Precision x Crit x Armor piercing x Area x perk factors
  TankScore = 70% Survival + 30% Offense;  DpsScore = 30% Survival + 70% Offense
  (survival and offense each normalised so the best combo = 100)
"""
from __future__ import annotations

import csv
import itertools
import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path

import perks as perk_effects

HERE = Path(__file__).parent
DAMAGE_TYPES = ("Blunt Armor", "Slash Armor", "Thrust Armor")
ATTRIBUTE_ORDER = ("STR", "AGI", "END", "INT", "DEX")
ARMOR_CLASS = {"Light": "Leggera", "Medium": "Media", "Heavy": "Pesante"}

TANK_WEIGHTS = (0.70, 0.30)      # (survival, offense)
DPS_WEIGHTS = (0.30, 0.70)
AVG_ARMOR_WEIGHT = 0.75          # rest goes to the weakest damage type
MAX_BLOCK = 0.75                 # cap so 1/(1-block) stays sane
EVASION_FACTOR = 0.5             # 1 evasion point ~ 0.5% survival
AP_REDUCTION_FACTOR = 0.5        # 1% armor piercing reduction ~ 0.5% survival
HEAVY_RESISTANCE = 1.30          # "Heavy" perk: +30% resistance
HEAVY_ATTACK_SPEED = 0.90        # "Heavy" perk: -10% attack speed
NOTCH_BONUS = 1.20               # Bouche "Notch": +20% precision & resistance with thrust weapon
CRIT_VALUE = 0.5                 # 1% crit ~ 0.5% damage
ARMOR_PIERCING_VALUE = 0.5       # 1% armor piercing ~ 0.5% damage
AREA_CHANCE_VALUE = 0.5          # 1% area chance ~ 0.5% damage
DAMAGE_RADIUS_VALUE = 0.25       # each metre of blast radius ~ +25% damage (more targets hit)
# Dual wield: the wiki gives no attack speed for off-hand daggers, nor how often thrown javelins are used.
OFFHAND_ATTACK_SHARE = 0.5       # off-hand dagger strikes at half the main weapon's attack rate
THROW_WINDOW_S = 60              # javelin ammo is spread over one minute of battle

# Two-hand weapons leave the left hand empty.
EMPTY_HAND = {"name": "— (due mani)", "slot": "none", "type": "Nessuno", "subtype": "Nessuno",
              "required_attributes": [], "perk": None, "mythic_perk": None, "stats": {}}


@dataclass(frozen=True)
class Combo:
    armor: dict
    left: dict
    weapon: dict

    @property
    def items(self) -> tuple[dict, dict, dict]:
        return (self.armor, self.left, self.weapon)


def load_items(path: Path = HERE / "items.json") -> dict[str, list[dict]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    slots: dict[str, list[dict]] = {"armor": [], "shield": [], "offhand": [], "weapon": [], "weapon2h": [],
                                     "support": []}
    for item in data["items"]:
        slots[item["slot"]].append(item)
    missing = [k for k, v in slots.items() if not v]
    if missing:
        raise ValueError(f"items.json has no items for: {', '.join(missing)}")
    return slots


def all_combos(slots: dict[str, list[dict]]) -> list[Combo]:
    left_hands = slots["shield"] + slots["offhand"]
    combos = [Combo(*c) for c in itertools.product(slots["armor"], left_hands, slots["weapon"])]
    combos += [Combo(a, EMPTY_HAND, w) for a, w in itertools.product(slots["armor"], slots["weapon2h"])]
    return combos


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


def required_attributes(combo: Combo) -> list[str]:
    needed = {a for i in combo.items for a in i["required_attributes"]}
    return [a for a in ATTRIBUTE_ORDER if a in needed]


def hands(combo: Combo) -> str:
    return {"shield": "1 mano + scudo", "offhand": "Doppia arma", "none": "2 mani"}[combo.left["slot"]]


def is_heavy(combo: Combo) -> bool:
    return combo.armor["perk"] == "Heavy"


def notch_active(combo: Combo) -> bool:
    return combo.left["perk"] == "Notch" and combo.weapon["type"] == "Thrust" \
        and combo.weapon["category"] != "Ranged"


def resistance(combo: Combo) -> float:
    res = total(combo, "Resistance")
    if is_heavy(combo):
        res *= HEAVY_RESISTANCE
    if notch_active(combo):
        res *= NOTCH_BONUS
    return res


def block_chance(combo: Combo, mythic: bool) -> float:
    block = stat(combo.left, "Block Chance(%)") + total(combo, "Parry Chance(%)")
    if mythic:
        block += perk_effects.MYTHIC_BLOCK_BONUS.get(combo.left["mythic_perk"] or "", 0)
    return block


def armor_by_type(combo: Combo) -> list[float]:
    return [stat(combo.armor, t) + stat(combo.left, t) for t in DAMAGE_TYPES]


def defense(combo: Combo) -> float:
    per_type = armor_by_type(combo)
    return AVG_ARMOR_WEIGHT * sum(per_type) / 3 + (1 - AVG_ARMOR_WEIGHT) * min(per_type)


def survival(combo: Combo, mythic: bool) -> float:
    block = min(block_chance(combo, mythic) / 100, MAX_BLOCK)
    value = defense(combo) / (1 - block)
    value /= 1 - stat(combo.armor, "DMG Reduction(%)") / 100
    value *= 1 + resistance(combo) / 100
    value *= 1 + EVASION_FACTOR * total(combo, "Evasion") / 100
    value *= 1 + AP_REDUCTION_FACTOR * stat(combo.left, "Armor Piercing Reduction(%)") / 100
    for name in perks(combo, mythic):
        value *= perk_effects.survival_factor(name)
    return value


def weapon_dps(weapon: dict) -> float:
    return stat(weapon, "Damage") * stat(weapon, "Attack per Minute") / 60


def offhand_dps(combo: Combo) -> float:
    """Estimated damage per second of a left-hand weapon (dual wield); 0 for shields and empty hands."""
    left = combo.left
    if left["slot"] != "offhand":
        return 0.0
    ammo = stat(left, "Ammunition")
    if ammo:
        return stat(left, "Damage") * ammo / THROW_WINDOW_S
    return stat(left, "Damage") * OFFHAND_ATTACK_SHARE * stat(combo.weapon, "Attack per Minute") / 60


def offense(combo: Combo, mythic: bool) -> float:
    weapon = combo.weapon
    value = (weapon_dps(weapon) + offhand_dps(combo)) * (HEAVY_ATTACK_SPEED if is_heavy(combo) else 1)
    value *= (1 + total(combo, "Precision") / 100) * (NOTCH_BONUS if notch_active(combo) else 1)
    value *= 1 + CRIT_VALUE * total(combo, "Crit Chance") / 100
    value *= 1 + ARMOR_PIERCING_VALUE * (stat(weapon, "Armor Piercing(%)") + stat(combo.left, "Armor Piercing(%)")) / 100
    value *= 1 + AREA_CHANCE_VALUE * stat(weapon, "Area Chance(%)") / 100
    value *= 1 + DAMAGE_RADIUS_VALUE * stat(weapon, "Damage Radius")
    if combo.left["perk"] == "Deflect":
        value *= 1 + 0.5 * block_chance(combo, mythic) / 100
    for name in perks(combo, mythic):
        value *= perk_effects.offense_factor(name)
    return value


def item_attributes(combo: Combo) -> str:
    parts = [f"{i['name']}: {', '.join(i['required_attributes']) or '—'}"
             for i in combo.items if i is not EMPTY_HAND]
    return " | ".join(parts)


def combo_row(combo: Combo, surv_n: float, off_n: float, mythic: bool) -> dict:
    blunt, slash, thrust = armor_by_type(combo)
    attrs = required_attributes(combo)
    return {
        "hands": hands(combo),
        "armor": combo.armor["name"], "armor_class": ARMOR_CLASS[combo.armor["type"]],
        "shield": combo.left["name"], "shield_class": combo.left["subtype"] if combo.left["slot"] == "offhand"
        else combo.left["type"],
        "role": "Distanza" if combo.weapon["category"] == "Ranged" else "Mischia",
        "weapon": combo.weapon["name"], "weapon_class": combo.weapon["subtype"],
        "damage_type": combo.weapon["type"],
        "required_attributes": ", ".join(attrs), "attribute_count": len(attrs),
        "item_attributes": item_attributes(combo),
        "tank_score": round(TANK_WEIGHTS[0] * surv_n + TANK_WEIGHTS[1] * off_n, 1),
        "dps_score": round(DPS_WEIGHTS[0] * surv_n + DPS_WEIGHTS[1] * off_n, 1),
        "survival_score": round(surv_n, 1), "offense_score": round(off_n, 1),
        "blunt_armor": blunt, "slash_armor": slash, "thrust_armor": thrust,
        "block_pct": block_chance(combo, mythic), "resistance": round(resistance(combo), 1),
        "evasion": total(combo, "Evasion"), "precision": total(combo, "Precision"),
        "weapon_dps": round(weapon_dps(combo.weapon), 1), "offhand_dps": round(offhand_dps(combo), 1),
        "range_m": stat(combo.weapon, "Range(M)"),
        "weight": total(combo, "Weight"),
        "perks": ", ".join(perks(combo, mythic)),
    }


def score_all(slots: dict[str, list[dict]], mythic: bool) -> list[dict]:
    raw = [(c, survival(c, mythic), offense(c, mythic)) for c in all_combos(slots)]
    best_surv = max(r[1] for r in raw)
    best_off = max(r[2] for r in raw)
    rows = [combo_row(c, 100 * s / best_surv, 100 * o / best_off, mythic) for c, s, o in raw]
    rows.sort(key=lambda r: (-r["tank_score"], -r["survival_score"], r["armor"], r["shield"], r["weapon"]))
    return [{"rank": rank, **row} for rank, row in enumerate(rows, 1)]


def write_sqlite(path: Path, slots: dict[str, list[dict]], rankings: dict[str, list[dict]]) -> None:
    path.unlink(missing_ok=True)
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE items (slot TEXT, name TEXT, category TEXT, subtype TEXT, type TEXT, epoch TEXT,"
                   " required_attributes TEXT, perk TEXT, perk_description TEXT, mythic_perk TEXT,"
                   " mythic_perk_description TEXT, stats_json TEXT)")
        db.executemany("INSERT INTO items VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", [
            (i["slot"], i["name"], i["category"], i["subtype"], i["type"], i["epoch"],
             ",".join(i["required_attributes"]), i["perk"], i["perk_description"], i["mythic_perk"],
             i["mythic_perk_description"], json.dumps(i["stats"]))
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
        for r in rows[:10]:
            print(f"{r['rank']:>4}. {r['tank_score']:5.1f}  {r['armor']} + {r['shield']} + {r['weapon']}"
                  f"  (surv {r['survival_score']}, off {r['offense_score']}, attr {r['required_attributes']})")


if __name__ == "__main__":
    main()
