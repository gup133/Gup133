"""Generate schieramento.html: a suggested army line-up where combos boost each other.

Usage:  python3 build_formation.py

Units, synergies and variants are hand-picked below; scores, attributes and perk texts are
looked up from items.json / build_db so the page always matches the database.
"""
from __future__ import annotations

import html
from pathlib import Path

import build_db

HERE = Path(__file__).parent
OUTPUT = HERE / "schieramento.html"
TEMPLATE = HERE / "schieramento_template.html"
EMPTY = build_db.EMPTY_HAND["name"]

# (id, line, nickname, armor, left hand, weapon, role text)
UNITS = [
    ("A", 1, "Muro", "Plate Armor", "Pavise Shield", "Morning Star",
     "Tank principale al centro. Regge la carica (40% di parata con Bulwark) e con lo Stun apre la strada al Boia."),
    ("B", 1, "Scudo anti-tiro", "Almain Rivet", "Pavise Shield", "Mace",
     "Secondo tank, sul lato esposto ai tiratori nemici: Rainproof toglie il 30% dei danni a distanza. "
     "Paralyze rallenta chi lo attacca."),
    ("C", 2, "Martello", "Chain Mail", EMPTY, "Pole Hammer",
     "Dietro i tank: con 2,2 m di portata colpisce sopra la prima linea e stordisce (Stun) i nemici agganciati ai tank."),
    ("D", 2, "Boia", "Chain Mail", EMPTY, "Executioner's Sword",
     "Sul fianco del Muro. No Mercy: +400% di danno contro i nemici storditi da Muro, Scudo anti-tiro, Martello e Balestriere."),
    ("E", 2, "Spaccacorazze", "Scale Armor", EMPTY, "Poleaxe",
     "Dietro lo Scudo anti-tiro: 3,3 m di portata, Armor Breaking abbassa l'armatura dei nemici del 12% a ogni stack."),
    ("F", 3, "Granatiere", "Coat of Plates", EMPTY, "Firecracker",
     "Il più vicino alla mischia tra i tiratori (12 m), grazie a un'armatura media robusta. Saboteur incendia e toglie "
     "il 12% di armatura a fanteria leggera e media: accende il bersaglio per l'Arciere."),
    ("G", 3, "Arciere", "Chain Mail", EMPTY, "Recurve Bow",
     "Signal Color: +100% precisione e +25% danno contro nemici feriti o in fiamme, cioè quelli colpiti dal Granatiere."),
    ("H", 3, "Balestriere", "Chain Mail", EMPTY, "Arbalest",
     "Disruption: ogni critico stordisce per 2 s, anche da 18 m. Fornisce bersagli storditi al Boia."),
]
SUPPORT = ("S", 2, "Cappellano", "Plague Doctor Armor", "Thurible",
           "Al centro, entro 5 m dai tank. Strong Believe (Mythic): +30% resistenza e +10% riduzione della perforazione "
           "agli alleati vicini a inizio battaglia. Cura i tank; con Bandage toglie sanguinamento e fuoco ai feriti.")

# (title, source unit ids, target unit ids, explanation, perks involved)
SYNERGIES = [
    ("Catena Stun → No Mercy", "ABCH", "D",
     "Muro e Scudo anti-tiro stordiscono con i critici della mazza, il Martello dalla seconda linea, il Balestriere da "
     "lontano. Ogni nemico stordito subisce +400% dal Boia e perde il 100% di evasione, quindi lo colpiscono tutti.",
     ["Stun", "Disruption", "No Mercy"]),
    ("Fuoco → Signal Color", "F", "G",
     "Il Granatiere incendia i bersagli (Saboteur, Fragmentation): l'Arciere contro nemici in fiamme ha precisione "
     "raddoppiata e +25% di danno. Il loro ruolo è proprio lavorare sullo stesso gruppo nemico.",
     ["Saboteur", "Fragmentation", "Signal Color"]),
    ("Armature rotte", "EF", "CDGH",
     "Armor Breaking (Spaccacorazze, si accumula) e Saboteur (Granatiere, solo su fanteria leggera e media) tolgono "
     "armatura ai nemici: tutti i danni del gruppo crescono, soprattutto quelli dei colpi lenti e pesanti.",
     ["Armor Breaking", "Saboteur"]),
    ("Uccisioni → difesa dei tank", "DEFG", "A",
     "Più nemici muoiono vicino al Muro, più dura: Blood Armor dà +20% di riduzione danni per 15 s dopo ogni uccisione "
     "(fino a 2 volte). È qui che Coat of Plates + Firecracker fa lavorare meglio un tank: non lo protegge "
     "direttamente, ma accelera le uccisioni davanti alla Plate Armor.",
     ["Blood Armor", "Adrenaline Rush", "Berserk"]),
    ("Cura e resistenza", "S", "AB",
     "Il Cappellano tiene in piedi i due tank e, a inizio scontro, alza la loro resistenza del 30%: è il momento "
     "dell'impatto, quando la prima linea subisce di più. Quick Support riduce del 20% il tempo di ricarica delle cure.",
     ["Strong Believe", "Combat Mode", "Quick Support", "Bandage"]),
    ("Controllo del fronte", "ABC", "FGH",
     "Paralyze (−25% velocità d'attacco, movimento ed evasione) e gli stordimenti bloccano i nemici sui tank: "
     "i tiratori della terza linea restano al sicuro e sparano su bersagli fermi.",
     ["Paralyze", "Stun"]),
    ("Riparo dai tiratori", "B", "EFG",
     "Lo Scudo anti-tiro assorbe i tiri da quel lato (Rainproof, 40% di parata): dietro di lui stanno le unità meno "
     "corazzate della seconda e terza linea.",
     ["Rainproof", "Bulwark"]),
]

# (title, swap text, combo (armor, left, weapon), why)
VARIANTS = [
    ("Contro eserciti con molti tiratori", "Granatiere → Granatiere stordente",
     ("Chain Mail", EMPTY, "Explosive Grenade"),
     "Concussion: −50% precisione e −80% movimento ai nemici colpiti dai critici. Riduce i colpi che arrivano ai tank."),
    ("Contro fanteria senza scudo", "Spaccacorazze → Falciatore",
     ("Scale Armor", EMPTY, "Guisarme"),
     "Merciless: +30% precisione e danno contro unità senza scudo; Interference rallenta il bersaglio."),
    ("Più cure, tank che si rigenera", "Scudo anti-tiro → Tank rigenerante",
     ("Lamellar Armor", "Pavise Shield", "Morning Star"),
     "Recovery: +40% cure ricevute. Con il Cappellano vicino dura più a lungo di quanto dica il suo punteggio."),
    ("Tank che contrattacca", "Muro → Duellante",
     ("Plate Armor", "Parrying Dagger", "Morning Star"),
     "Riposte: dopo una parata +60% di probabilità di critico per 4 s, quindi più Stun per il Boia. Meno difesa del Pavise."),
]


def lookup_rows(slots: dict) -> dict[tuple[str, str, str], dict]:
    return {(r["armor"], r["shield"], r["weapon"]): r for r in build_db.score_all(slots, mythic=True)}


def item_index(slots: dict) -> dict[str, dict]:
    return {i["name"]: i for items in slots.values() for i in items}


def perk_texts(slots: dict) -> dict[str, str]:
    texts = {}
    for item in item_index(slots).values():
        if item["perk"]:
            texts[item["perk"]] = item["perk_description"]
        if item["mythic_perk"]:
            texts[item["mythic_perk"]] = f"[Mythic – {item['name']}] {item['mythic_perk_description']}"
    return texts


def resolve(slots: dict) -> dict:
    """Check every name against the database and collect the numbers shown on the page."""
    rows, items = lookup_rows(slots), item_index(slots)
    units = []
    for uid, line, nick, armor, left, weapon, role in UNITS:
        row = rows.get((armor, left, weapon))
        if row is None:
            raise KeyError(f"Combo not in database: {armor} + {left} + {weapon}")
        units.append({"id": uid, "line": line, "nick": nick, "combo": f"{armor} + {weapon}" if left == EMPTY
                      else f"{armor} + {left} + {weapon}", "role": role, "row": row})
    sid, sline, snick, sarmor, sweapon, srole = SUPPORT
    support_items = [items[sarmor], items[sweapon]]
    attrs = [a for a in build_db.ATTRIBUTE_ORDER if any(a in i["required_attributes"] for i in support_items)]
    perks = [i["perk"] for i in support_items] + [i["mythic_perk"] for i in support_items if i["mythic_perk"]]
    units.append({"id": sid, "line": sline, "nick": snick, "combo": f"{sarmor} + {sweapon}", "role": srole,
                  "row": {"survival_score": None, "offense_score": None, "required_attributes": ", ".join(attrs),
                          "perks": ", ".join(perks), "range_m": None}})
    ids = {u["id"] for u in units}
    known_perks = perk_texts(slots)
    for title, src, dst, _, perk_list in SYNERGIES:
        if not set(src + dst) <= ids:
            raise KeyError(f"Synergy {title!r} names an unknown unit")
        unknown = [p for p in perk_list if p not in known_perks]
        if unknown:
            raise KeyError(f"Synergy {title!r} names unknown perks: {unknown}")
    variants = []
    for title, swap, combo, why in VARIANTS:
        row = rows.get(combo)
        if row is None:
            raise KeyError(f"Variant combo not in database: {combo}")
        variants.append({"title": title, "swap": swap, "combo": " + ".join(c for c in combo if c != EMPTY),
                         "why": why, "row": row})
    return {"units": units, "variants": variants, "perks": known_perks}


def e(text: object) -> str:
    return html.escape(str(text))


def perk_tags(names: list[str], perks: dict[str, str]) -> str:
    return "".join(f'<span class="tag" title="{e(perks.get(n, n))}">{e(n)}</span>' for n in names if n)


def attr_tags(attrs: str) -> str:
    return "".join(f'<span class="attr">{e(a)}</span>' for a in attrs.split(", ") if a)


def pct(value: float | None, cls: str) -> str:
    if value is None:
        return '<span class="muted">—</span>'
    return (f'<span class="pct {cls}"><span class="track"><span class="fill" style="width:{value}%"></span></span>'
            f'{value:.0f}%</span>')


def render_board(units: list[dict]) -> str:
    lines = {1: "Prima linea", 2: "Seconda linea", 3: "Terza linea – tiratori"}
    out = ['<div class="enemy">▲ NEMICO ▲</div>']
    for line, label in lines.items():
        tokens = "".join(f'<a class="token l{u["line"]}{" sup" if u["id"] == SUPPORT[0] else ""}" href="#u-{u["id"]}">'
                         f'<b>{e(u["id"])}</b>{e(u["nick"])}</a>' for u in units if u["line"] == line)
        out.append(f'<div class="row"><span class="rowlbl">{label}</span><div class="tokens">{tokens}</div></div>')
    return "\n".join(out)


def render_units(units: list[dict], perks: dict[str, str]) -> str:
    cards = []
    for u in units:
        r = u["row"]
        reach = f' · portata {r["range_m"]} m' if r["range_m"] else ""
        cards.append(f'''<article class="unit" id="u-{e(u["id"])}">
  <header><span class="uid l{u["line"]}">{e(u["id"])}</span><div><h3>{e(u["nick"])}</h3>
  <div class="combo">{e(u["combo"])}</div></div></header>
  <p>{e(u["role"])}</p>
  <div class="stats"><span>Sopravv. {pct(r["survival_score"], "surv")}</span><span>Danno {pct(r["offense_score"], "dmg")}</span></div>
  <div class="meta">Attributi {attr_tags(r["required_attributes"])}<span class="muted">{e(reach)}</span></div>
  <div>{perk_tags(r["perks"].split(", "), perks)}</div>
</article>''')
    return "\n".join(cards)


def render_synergies(units: list[dict], perks: dict[str, str]) -> str:
    nick = {u["id"]: u["nick"] for u in units}
    who = lambda ids: ", ".join(f'<a href="#u-{i}">{e(i)} {e(nick[i])}</a>' for i in ids)
    return "\n".join(f'''<article class="syn">
  <h3><span class="num">{n}</span>{e(title)}</h3>
  <div class="flow"><span>{who(src)}</span><span class="arrow">→</span><span>{who(dst)}</span></div>
  <p>{e(text)}</p><div>{perk_tags(perk_list, perks)}</div>
</article>''' for n, (title, src, dst, text, perk_list) in enumerate(SYNERGIES, 1))


def render_matrix(units: list[dict]) -> str:
    ids = [u["id"] for u in units]
    marks: dict[tuple[str, str], list[int]] = {}
    for n, (_, src, dst, _, _) in enumerate(SYNERGIES, 1):
        for s in src:
            for d in dst:
                if s != d:
                    marks.setdefault((s, d), []).append(n)
    head = "".join(f"<th>{e(i)}</th>" for i in ids)
    body = []
    for s in ids:
        cells = []
        for d in ids:
            nums = marks.get((s, d), [])
            text = "·".join(map(str, nums)) or ("—" if s == d else "")
            cells.append(f'<td class="{"on" if nums else ""}">{text}</td>')
        body.append(f"<tr><th>{e(s)}</th>{''.join(cells)}</tr>")
    return (f'<table class="matrix"><thead><tr><th>aiuta ↓ · aiutato →</th>{head}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table>')


def render_variants(variants: list[dict], perks: dict[str, str]) -> str:
    return "\n".join(f'''<article class="var"><h3>{e(v["title"])}</h3><div class="swap">{e(v["swap"])}</div>
  <div class="combo">{e(v["combo"])}</div><p>{e(v["why"])}</p>
  <div class="stats"><span>Sopravv. {pct(v["row"]["survival_score"], "surv")}</span><span>Danno {pct(v["row"]["offense_score"], "dmg")}</span></div>
  <div class="meta">Attributi {attr_tags(v["row"]["required_attributes"])}</div>
  <div>{perk_tags(v["row"]["perks"].split(", "), perks)}</div></article>''' for v in variants)


def render(data: dict) -> str:
    units, perks = data["units"], data["perks"]
    return (TEMPLATE.read_text(encoding="utf-8")
            .replace("__BOARD__", render_board(units))
            .replace("__UNITS__", render_units(units, perks))
            .replace("__SYNERGIES__", render_synergies(units, perks))
            .replace("__MATRIX__", render_matrix(units))
            .replace("__VARIANTS__", render_variants(data["variants"], perks)))


def main() -> None:
    OUTPUT.write_text(render(resolve(build_db.load_items())), encoding="utf-8")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
