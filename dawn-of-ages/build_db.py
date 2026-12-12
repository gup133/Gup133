"""Build a ranked database of equipment combos for Dawn of Ages, from the item stats in items.json.

Combos: armor (light, medium, heavy) + left hand (shield, or off-hand weapon = dual wield) + one-hand weapon,
        and armor + two-hand weapon (melee, bows, crossbows, firearms, grenades), left hand empty.
Items: wiki items (items.json, Legendary stats) + unique items read from the user's screenshots
       (unique_items.json). A unique item always has its rolled perk, base perk and unique perk active.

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
PRECISION_VALUE = 0.5            # 1 precision ~ 0.5% damage (unique items reach 200+ precision)
CRIT_VALUE = 0.5                 # 1% crit ~ 0.5% damage, x (1 + crit damage %)
ARMOR_PIERCING_VALUE = 0.5       # 1% armor piercing ~ 0.5% damage
AREA_CHANCE_VALUE = 0.5          # 1% area chance ~ 0.5% damage
DAMAGE_RADIUS_VALUE = 0.25       # each metre of blast radius ~ +25% damage (more targets hit)
BLOCK_IGNORE_VALUE = 0.25        # 1% block ignore ~ 0.25% damage
CRIT_DR_VALUE = 0.25             # 1% crit damage reduction ~ 0.25% survival
AREA_DR_VALUE = 0.15             # 1% area damage reduction ~ 0.15% survival
# Troop Reduction: an item with -2 takes 2 soldiers out of the unit. Fewer soldiers = less total health and less
# total damage, so both scores are multiplied by (soldiers left / full unit). The wiki does not give the full
# unit size: change it here (or with the "Uomini per unità" box in the HTML page).
BASE_TROOP_SIZE = 20

# Corrections from the player's in-game screenshots where the wiki is incomplete or outdated.
# The wiki lists no Mythic perk for the Morning Star ("/"); in game it is "Enormous".
MYTHIC_FIXES = {
    "Morning Star": {"mythic_perk": "Enormous",
                     "mythic_perk_description": "Troop Size will not be reduced by armor or shield.",
                     "perk_description": "A critical hit has a 75% chance to stun the target. This also reduces "
                                         "Evasion, Parry chance and Block chance by -70%. (3s, cooldown 5s)",
                     "mythic_keeps_armor_shield_troops": True},
}
# Dual wield: the wiki gives no attack speed for off-hand daggers, nor how often thrown javelins are used.
OFFHAND_ATTACK_SHARE = 0.5       # off-hand dagger strikes at half the main weapon's attack rate
THROW_WINDOW_S = 60              # javelin ammo is spread over one minute of battle

# Two-hand weapons leave the left hand empty.
EMPTY_HAND = {"name": "— (due mani)", "slot": "none", "type": "Nessuno", "subtype": "Nessuno",
              "required_attributes": [], "perk": None, "mythic_perk": None, "stats": {}}
# One-hand weapon with nothing in the left hand: only for armors that forbid shields/off-hands (Infiltration).
FREE_HAND = {**EMPTY_HAND, "name": "— (mano libera)"}
NO_LEFT_HAND_PERKS = {"Infiltration"}


@dataclass(frozen=True)
class Combo:
    armor: dict
    left: dict
    weapon: dict

    @property
    def items(self) -> tuple[dict, dict, dict]:
        return (self.armor, self.left, self.weapon)


def load_items(path: Path = HERE / "items.json",
               unique_path: Path | None = HERE / "unique_items.json") -> dict[str, list[dict]]:
    items = json.loads(path.read_text(encoding="utf-8"))["items"]
    if unique_path is not None and unique_path.exists():
        items = items + json.loads(unique_path.read_text(encoding="utf-8"))["items"]
    slots: dict[str, list[dict]] = {"armor": [], "shield": [], "offhand": [], "weapon": [], "weapon2h": [],
                                     "support": []}
    items = [{**item, **MYTHIC_FIXES[item["name"]]} if item["name"] in MYTHIC_FIXES and not item["mythic_perk"]
             else item for item in items]
    for item in items:
        if item["slot"] not in slots:
            raise ValueError(f"{item['name']}: unknown slot {item['slot']!r}")
        slots[item["slot"]].append(item)
    missing = [k for k, v in slots.items() if not v]
    if missing:
        raise ValueError(f"items.json has no items for: {', '.join(missing)}")
    return slots


def forbids_left_hand(armor: dict) -> bool:
    return armor["mythic_perk"] in NO_LEFT_HAND_PERKS


def all_combos(slots: dict[str, list[dict]]) -> list[Combo]:
    left_hands = slots["shield"] + slots["offhand"]
    combos = []
    for armor in slots["armor"]:
        lefts = [FREE_HAND] if forbids_left_hand(armor) else left_hands
        combos += [Combo(armor, left, w) for left, w in itertools.product(lefts, slots["weapon"])]
        combos += [Combo(armor, EMPTY_HAND, w) for w in slots["weapon2h"]]
    return combos


def is_unique(item: dict) -> bool:
    return item.get("rarity") == "Unique"


def stat(item: dict, key: str) -> float:
    value = item["stats"].get(key, 0)
    return value if isinstance(value, (int, float)) else 0


def total(combo: Combo, key: str) -> float:
    return sum(stat(i, key) for i in combo.items)


def perks(combo: Combo, mythic: bool) -> list[str]:
    """Active perks: base perks, plus the Mythic perk (when mythic) and, for unique items,
    the rolled perk and the unique perk, which are always active."""
    names = [i["perk"] for i in combo.items if i["perk"]]
    names += [i["rolled_perk"] for i in combo.items if is_unique(i) and i.get("rolled_perk")]
    names += [i["mythic_perk"] for i in combo.items if i["mythic_perk"] and (mythic or is_unique(i))]
    return names


def perk_total(combo: Combo, mythic: bool, table: dict[str, float]) -> float:
    return sum(table.get(p, 0) for p in perks(combo, mythic))


def required_attributes(combo: Combo) -> list[str]:
    needed = {a for i in combo.items for a in i["required_attributes"]}
    return [a for a in ATTRIBUTE_ORDER if a in needed]


def hands(combo: Combo) -> str:
    if combo.left is FREE_HAND:
        return "1 mano"
    return {"shield": "1 mano + scudo", "offhand": "Doppia arma", "none": "2 mani"}[combo.left["slot"]]


def is_heavy(combo: Combo) -> bool:
    return combo.armor["perk"] == "Heavy"


def has_perk(combo: Combo, name: str, mythic: bool = True) -> bool:
    return name in perks(combo, mythic)


def notch_active(combo: Combo) -> bool:
    return combo.left["perk"] == "Notch" and combo.weapon["type"] == "Thrust" \
        and combo.weapon["category"] != "Ranged"


def resistance(combo: Combo) -> float:
    res = total(combo, "Resistance")
    if has_perk(combo, "Resistant"):
        res *= perk_effects.ROLLED_BONUS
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
    boosts = {"Slash Armor": "Guarded", "Thrust Armor": "Fortified"}   # rolled perks: +28% of that armor type
    return [(stat(combo.armor, t) + stat(combo.left, t))
            * (perk_effects.ROLLED_BONUS if boosts.get(t) and has_perk(combo, boosts[t]) else 1)
            for t in DAMAGE_TYPES]


def evasion(combo: Combo) -> float:
    return total(combo, "Evasion") + perk_total(combo, True, perk_effects.EVASION_BONUS)


def defense(combo: Combo) -> float:
    per_type = armor_by_type(combo)
    return AVG_ARMOR_WEIGHT * sum(per_type) / 3 + (1 - AVG_ARMOR_WEIGHT) * min(per_type)


def survival(combo: Combo, mythic: bool) -> float:
    block = min(block_chance(combo, mythic) / 100, MAX_BLOCK)
    value = defense(combo) / (1 - block)
    value /= 1 - min(total(combo, "DMG Reduction(%)"), 60) / 100
    value *= 1 + resistance(combo) / 100
    value *= 1 + EVASION_FACTOR * evasion(combo) / 100
    ap_red = total(combo, "Armor Piercing Reduction(%)") + perk_total(combo, mythic, perk_effects.AP_REDUCTION_BONUS)
    value *= 1 + AP_REDUCTION_FACTOR * ap_red / 100
    crit_dr = total(combo, "Crit DMG Reduction(%)") + perk_total(combo, mythic, perk_effects.CRIT_DR_BONUS)
    value *= 1 + CRIT_DR_VALUE * crit_dr / 100
    area_dr = total(combo, "Area DMG Reduction(%)") + perk_total(combo, mythic, perk_effects.AREA_DR_BONUS)
    value *= 1 + AREA_DR_VALUE * area_dr / 100
    for name in perks(combo, mythic):
        value *= perk_effects.survival_factor(name)
    return value


def troop_reduction(combo: Combo, mythic: bool = True) -> float:
    """Soldiers taken out by the items (negative). With a Mythic "Enormous" item (Morning Star) the armor
    and the shield take no soldiers; the weapon's own reduction still counts."""
    protected = mythic and any(i.get("mythic_keeps_armor_shield_troops") for i in combo.items)
    return sum(stat(i, "Troop Reduction") for i in combo.items
               if not (protected and (i is combo.armor or i["slot"] == "shield")))


def troop_factor(combo: Combo, base_size: int = BASE_TROOP_SIZE, mythic: bool = True) -> float:
    """Share of the unit left after the items' Troop Reduction (at least one soldier)."""
    return max(base_size + troop_reduction(combo, mythic), 1) / base_size


def weapon_dps(weapon: dict) -> float:
    """Damage x attacks per minute / 60. The game's own DPS, when known (unique items), wins:
    it matches this formula except for area weapons such as the Holy Grenade."""
    return stat(weapon, "In-game DPS") or stat(weapon, "Damage") * stat(weapon, "Attack per Minute") / 60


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
    value *= 1 + perk_total(combo, mythic, perk_effects.ATTACK_SPEED_BONUS) / 100
    apm = stat(weapon, "Attack per Minute")
    if apm:
        value *= 1 + perk_total(combo, mythic, perk_effects.EXTRA_APM) / apm
    precision = total(combo, "Precision") * (1 + perk_total(combo, mythic, perk_effects.PRECISION_BONUS) / 100)
    value *= (1 + PRECISION_VALUE * precision / 100) * (NOTCH_BONUS if notch_active(combo) else 1)
    crit = total(combo, "Crit Chance") + perk_total(combo, mythic, perk_effects.CRIT_CHANCE_BONUS)
    crit_dmg = total(combo, "Crit DMG(%)") + perk_total(combo, mythic, perk_effects.CRIT_DMG_BONUS)
    value *= 1 + CRIT_VALUE * min(crit, 100) / 100 * (1 + crit_dmg / 100)
    value *= 1 + BLOCK_IGNORE_VALUE * stat(weapon, "Block Ignore Chance(%)") / 100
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


def combo_row(combo: Combo, surv_n: float, off_n: float, mythic: bool, surv_base: float, off_base: float) -> dict:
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
        "troop_reduction": troop_reduction(combo, mythic), "troops": BASE_TROOP_SIZE + troop_reduction(combo, mythic),
        "survival_base": round(surv_base, 3), "offense_base": round(off_base, 3),
        "blunt_armor": round(blunt), "slash_armor": round(slash), "thrust_armor": round(thrust),
        "block_pct": block_chance(combo, mythic), "resistance": round(resistance(combo), 1),
        "evasion": evasion(combo), "precision": total(combo, "Precision"),
        "weapon_dps": round(weapon_dps(combo.weapon), 1), "offhand_dps": round(offhand_dps(combo), 1),
        "range_m": stat(combo.weapon, "Range(M)"),
        "weight": total(combo, "Weight"),
        "perks": ", ".join(perks(combo, mythic)),
        "unique_items": [i["name"] for i in combo.items if is_unique(i)],
    }


def score_all(slots: dict[str, list[dict]], mythic: bool) -> list[dict]:
    """Scores per soldier (base, before Troop Reduction) and for the whole unit (x troop_factor), each
    normalised so the best combo = 100."""
    raw = [(c, survival(c, mythic), offense(c, mythic), troop_factor(c, mythic=mythic)) for c in all_combos(slots)]
    max_s, max_o = max(r[1] for r in raw), max(r[2] for r in raw)
    max_su, max_ou = max(r[1] * r[3] for r in raw), max(r[2] * r[3] for r in raw)
    rows = [combo_row(c, 100 * s * f / max_su, 100 * o * f / max_ou, mythic, 100 * s / max_s, 100 * o / max_o)
            for c, s, o, f in raw]
    rows.sort(key=lambda r: (-r["tank_score"], -r["survival_score"], r["armor"], r["shield"], r["weapon"]))
    return [{"rank": rank, **row} for rank, row in enumerate(rows, 1)]


def flat(value):
    return ", ".join(value) if isinstance(value, list) else value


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
                           [tuple(flat(r[c]) for c in cols) for r in rows])


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows({k: flat(v) for k, v in r.items()} for r in rows)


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
