"""Estimated effect of every item perk on the combo scores (rough, documented guesses).

Each value is a multiplier on the survival or offense score; 1.0 means "not modelled".
Perks that change a stat directly (Heavy, Notch, Bulwark, Missile Cover) are handled in build_db.py.
"""

# Base perks (Legendary and Mythic items).
SURVIVAL = {
    "Tanky": 1.03,                # 25% chance +30% armor for 1.1s, 3s CD
    "Lantern Flare": 1.15,        # targeted enemy -40% precision
    "Adrenaline Rush": 1.05,      # +25% resistance for 9s after kills
    "Concussion": 1.04,           # crit: enemy -80% move speed, -50% precision
}
OFFENSE = {
    # melee
    "Stun": 1.10, "Anti Shield": 1.08, "Armor Breaking": 1.08, "Bleeding": 1.08,
    "Sword Dance": 1.08, "Dash": 1.03, "Counter Attack": 1.03,
    "Crippling": 1.08, "Bodkin Point": 1.08, "Interference": 1.08,
    "No Mercy": 1.0,              # +400% only vs stunned units: needs another stun source
    # armors
    "Integrity": 1.05, "Berserk": 1.05,
    # ranged
    "Calibration": 1.10, "Torment": 1.10, "Burning": 1.08, "Siegebreaker": 1.15,
    "Piercing Shot": 1.10, "Saboteur": 1.06,
    # left hand
    "Punishing Hit": 1.08, "Life Ender": 1.08, "Riposte": 1.08,
}

# Stat perks: added to the named stat (percentage points), or multiplying it (ROLLED_BONUS).
ROLLED_BONUS = 1.28               # Guarded (slash armor), Fortified (thrust armor), Resistant (resistance)
EVASION_BONUS = {"Swift": 20}
ATTACK_SPEED_BONUS = {"Swift": 10, "Berserk": 4}          # Berserk: 40% chance x +20% for 5s
EXTRA_APM = {"Steady Aim": 2}
PRECISION_BONUS = {"Steady Aim": 20}                      # % of the combo's precision
CRIT_CHANCE_BONUS = {"Lucky Strike": 28}
CRIT_DMG_BONUS = {"Devastating": 28}
AP_REDUCTION_BONUS = {"Iron Fortress": 25, "Durable": 20}
CRIT_DR_BONUS = {"Durable": 30}
AREA_DR_BONUS = {"Iron Fortress": 25}

# Extra perks of Mythic items, and the unique perk of unique items.
MYTHIC_BLOCK_BONUS = {"Bulwark": 25, "Missile Cover": 10}
MYTHIC_SURVIVAL = {
    "Slow but Steady": 1.25,      # +150% resistance, but only for the first 22s
    "Rainproof": 1.10,            # -30% ranged damage (~1/3 of incoming)
    "Blood Armor": 1.10,          # +20% DR after kills, stacks x2
    "Recovery": 1.05,             # +40% healing received
    "Seam of Evasion": 1.05,      # +150% evasion vs thrust attacks
    "Shatterproof": 1.05,         # +50% DR vs area damage
    # unique items
    "Defence Tower": 1.08,        # blocks: +5% armor (3 stacks) and area DR aura for allies
    "Unyielding Stance": 1.12,    # parry: +20% resistance and +20% DR (3 stacks)
    "Avalanche": 1.05,            # +20% DR after being blocked
    "Cold Blood": 1.10,           # parry: enemy -80% attack speed, -30% resistance
    "Eclipse": 1.06,              # crit: enemy -40% crit chance
    "Vortex": 1.03,               # hit units -12% range
    "Infiltration": 1.10,         # almost no aggro until the first attack
    "Flowing Steel": 1.04,        # evading: +50% parry chance
}
MYTHIC_OFFENSE = {
    "Paralyze": 1.06, "Bong Bong": 1.05, "Reckless Swing": 1.04, "Shield Rush": 1.04,
    "Killing Spree": 1.08, "Highland Momentum": 1.04, "Merciless": 1.10,
    "Killer Instinct": 1.06, "Mirror Damage": 1.05,
    "Signal Color": 1.10, "Greek Fire": 1.30, "Falcon's Prey": 1.06, "Epicentre": 1.25,
    "Disruption": 1.08, "Blast": 1.05, "Headshot": 1.10, "Fragmentation": 1.40,
    # unique items
    "Rupture": 1.08, "Dragon Bite": 1.15, "Martyr": 1.10, "Avalanche": 1.10, "Black Powder Surge": 1.10,
    "Suppression": 1.06, "Rivers of Blood": 1.15, "Flowing Steel": 1.05, "Cold Blood": 1.05,
    "Infiltration": 1.05,         # first strike from behind the enemy lines
}


def survival_factor(name: str) -> float:
    return SURVIVAL.get(name, 1.0) * MYTHIC_SURVIVAL.get(name, 1.0)


def offense_factor(name: str) -> float:
    return OFFENSE.get(name, 1.0) * MYTHIC_OFFENSE.get(name, 1.0)
