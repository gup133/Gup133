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

# Extra perks of Mythic items.
MYTHIC_BLOCK_BONUS = {"Bulwark": 25, "Missile Cover": 10}
MYTHIC_SURVIVAL = {
    "Slow but Steady": 1.25,      # +150% resistance, but only for the first 22s
    "Rainproof": 1.10,            # -30% ranged damage (~1/3 of incoming)
    "Blood Armor": 1.10,          # +20% DR after kills, stacks x2
    "Recovery": 1.05,             # +40% healing received
    "Seam of Evasion": 1.05,      # +150% evasion vs thrust attacks
    "Shatterproof": 1.05,         # +50% DR vs area damage
}
MYTHIC_OFFENSE = {
    "Paralyze": 1.06, "Bong Bong": 1.05, "Reckless Swing": 1.04, "Shield Rush": 1.04,
    "Killing Spree": 1.08, "Highland Momentum": 1.04, "Merciless": 1.10,
    "Killer Instinct": 1.06, "Mirror Damage": 1.05,
    "Signal Color": 1.10, "Greek Fire": 1.30, "Falcon's Prey": 1.06, "Epicentre": 1.25,
    "Disruption": 1.08, "Blast": 1.05, "Headshot": 1.10, "Fragmentation": 1.40,
}


def survival_factor(name: str) -> float:
    return SURVIVAL.get(name, 1.0) * MYTHIC_SURVIVAL.get(name, 1.0)


def offense_factor(name: str) -> float:
    return OFFENSE.get(name, 1.0) * MYTHIC_OFFENSE.get(name, 1.0)
