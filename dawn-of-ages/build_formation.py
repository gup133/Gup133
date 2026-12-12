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

# (id, line, nickname, armor, left hand, weapon, role text). Line 0 = behind the enemy lines.
# Each unique item exists once, so each is used by at most one unit.
UNITS = [
    ("A", 1, "Torre", "Gaya Armor", "Tower Shield", "Tizona",
     "Tank principale al centro, la combo più resistente del database. Iron Fortress lo protegge da granate e "
     "perforazione; ogni parata (27% con la Tower Shield) attiva Defence Tower sugli alleati vicini. "
     "Suppression: i suoi critici tolgono i buff ai nemici."),
    ("B", 1, "Polveriera", "Black Prince Brigandine", "Trident de Montserrat", "Blackbeard's Sword",
     "Secondo tank, offensivo, sul lato del Granatiere. Black Powder Surge: ogni nemico colpito ha −50% resistenza e "
     "subisce il doppio dei danni da fuoco per 4 s. Cold Blood: dopo una parata il nemico perde l'80% di velocità "
     "d'attacco e il 30% di resistenza."),
    ("C", 2, "Martello", "Chain Mail", EMPTY, "Pole Hammer",
     "Dietro i tank: con 2,2 m di portata colpisce sopra la prima linea e stordisce (Stun) i nemici agganciati ai tank."),
    ("D", 2, "Boia", "Chain Mail", EMPTY, "Executioner's Sword",
     "Sul fianco della Torre. No Mercy: +400% di danno contro i nemici storditi dal Martello e dal Balestriere."),
    ("E", 2, "Spaccacorazze", "Scale Armor", EMPTY, "Tabar Zin",
     "Dietro la Polveriera: Armor Breaking abbassa l'armatura dei nemici a ogni critico (52% di critico), "
     "Vortex toglie il 12% di gittata a chi colpisce, il 50% di colpi ad area prende più nemici."),
    ("F", 3, "Granatiere", "Coat of Plates", EMPTY, "Firecracker",
     "Dietro la Polveriera, a 12 m: lancia sui nemici appena colpiti da Black Powder Surge, che subiscono il doppio "
     "dei danni da fuoco. Saboteur incendia e toglie armatura: accende il bersaglio per l'Arciere."),
    ("G", 3, "Arciere", "Chain Mail", EMPTY, "Recurve Bow",
     "Signal Color: +100% precisione e +25% danno contro nemici feriti o in fiamme, cioè quelli del Granatiere."),
    ("H", 3, "Balestriere", "Chain Mail", EMPTY, "Arbalest",
     "Disruption: ogni critico stordisce per 2 s, anche da 18 m. Fornisce bersagli storditi al Boia."),
    ("I", 3, "Cecchino", "Janissary Armor", EMPTY, "Dragon Reflex Bow",
     "Il tiratore più forte, a 25 m. Dragon Bite: +30% danno e +20% perforazione contro nemici sopra il 50% di "
     "vita, quindi apre il fuoco sui nemici che arrivano. Steady Aim e Calibration alzano la precisione."),
    ("J", 0, "Infiltrato", "Togakure Armor", EMPTY, "Katana",
     "Entra dal lato opposto del campo (Infiltration) e quasi non attira nemici fino al primo colpo: va sui "
     "tiratori nemici. Rupture toglie resistenza e armatura, Rivers of Blood fa sanguinare e dimezza le cure."),
]
SUPPORT = ("S", 2, "Cappellano", "Plague Doctor Armor", "Thurible",
           "Al centro, entro 5 m dai tank. Strong Believe (Mythic): +30% resistenza e +10% riduzione della perforazione "
           "agli alleati vicini a inizio battaglia. Cura i tank; con Bandage toglie sanguinamento e fuoco ai feriti.")

# (title, source unit ids, target unit ids, explanation, perks involved)
SYNERGIES = [
    ("Polvere nera → fuoco", "B", "FG",
     "Il tuo esempio, rovesciato: qui è il tank a far lavorare meglio il Granatiere. Ogni nemico colpito dalla "
     "Polveriera ha per 4 s −50% resistenza e +100% danni da fuoco: le granate del Granatiere e il fuoco di "
     "Saboteur e Fragmentation fanno il doppio. Il Granatiere va dietro la Polveriera.",
     ["Black Powder Surge", "Saboteur", "Fragmentation"]),
    ("Fuoco → Signal Color", "F", "G",
     "Il Granatiere incendia i bersagli: l'Arciere contro nemici in fiamme ha precisione raddoppiata e +25% di danno.",
     ["Saboteur", "Fragmentation", "Signal Color"]),
    ("Catena Stun → No Mercy", "CH", "D",
     "Il Martello stordisce dalla seconda linea, il Balestriere da lontano. Ogni nemico stordito subisce +400% dal "
     "Boia e perde il 100% di evasione, quindi lo colpiscono tutti.",
     ["Stun", "Disruption", "No Mercy"]),
    ("Resistenza a pezzi", "BJ", "CDEGHI",
     "Cold Blood (−30%) e Black Powder Surge (−50%) della Polveriera e Rupture dell'Infiltrato (−12% a critico, "
     "5 volte) abbassano la resistenza dei nemici: tutti gli altri colpiscono più forte.",
     ["Cold Blood", "Black Powder Surge", "Rupture"]),
    ("Armature rotte", "EFJ", "CDGHI",
     "Armor Breaking (Spaccacorazze), Saboteur (Granatiere) e Rupture (Infiltrato) tolgono armatura ai nemici: "
     "crescono i danni di tutto il gruppo, soprattutto dei colpi lenti e pesanti.",
     ["Armor Breaking", "Saboteur", "Rupture"]),
    ("Torre di difesa", "A", "BCDES",
     "Ogni parata della Torre dà +5% armatura a lei e +5% di riduzione dei danni ad area agli alleati entro 6 m, "
     "fino a 3 volte: la seconda linea e il Cappellano devono stare a ridosso della Torre.",
     ["Defence Tower", "Tanky", "Iron Fortress"]),
    ("Uccisioni → Berserk", "DEFG", "B",
     "Più nemici muoiono davanti alla Polveriera, più colpisce in fretta: Berserk dà il 40% di probabilità di +20% "
     "velocità d'attacco dopo ogni uccisione, e più colpi vuol dire più Black Powder Surge.",
     ["Berserk", "Black Powder Surge"]),
    ("Cura e resistenza", "S", "AB",
     "Il Cappellano tiene in piedi i due tank e, a inizio scontro, alza la loro resistenza del 30%: è il momento "
     "dell'impatto, quando la prima linea subisce di più. Quick Support riduce del 20% il tempo di ricarica delle cure.",
     ["Strong Believe", "Combat Mode", "Quick Support", "Bandage"]),
    ("Spegnere il nemico", "ACE", "FGHI",
     "Suppression toglie i buff ai nemici, Vortex riduce la loro gittata del 12%, lo Stun li ferma: restano bloccati "
     "sui tank e i tiratori della terza linea sparano su bersagli fermi.",
     ["Suppression", "Vortex", "Stun"]),
    ("Prima e dopo", "I", "G",
     "Cecchino e Arciere si dividono i bersagli: Dragon Bite rende di più sui nemici ancora sani (sopra il 50%), "
     "Signal Color su quelli feriti o in fiamme. Il Cecchino apre, l'Arciere finisce.",
     ["Dragon Bite", "Signal Color"]),
    ("Doppio fronte", "J", "FGHI",
     "L'Infiltrato attacca i tiratori nemici da dietro: invece di bersagliare la nostra terza linea, devono girarsi "
     "o scappare. Il suo sanguinamento riduce anche le cure che ricevono.",
     ["Infiltration", "Rivers of Blood"]),
]

# (title, swap text, combo (armor, left, weapon), why)
VARIANTS = [
    ("Contro eserciti con molti critici", "Granatiere → Granatiere sacro",
     ("Coat of Plates", EMPTY, "Holy Grenade"),
     "Eclipse: −40% probabilità di critico ai nemici colpiti, Concussion: −50% precisione e −80% movimento. "
     "Protegge i tank, ma è danno contundente: si perde la sinergia col fuoco della Polveriera."),
    ("Contro muri di scudi", "Boia → Sfondascudi",
     ("Chain Mail", EMPTY, "Kai Shan Fu"),
     "Avalanche: dopo una parata nemica +100% di probabilità di ignorare la parata e +15% velocità. "
     "Già di base ignora il 46% delle parate."),
    ("Più danno in prima linea", "Polveriera → Duellante",
     ("Black Prince Brigandine", "Trident de Montserrat", "Holy Lance"),
     "7° nel database: la lancia fa più danno (Martyr: +1% per ogni alleato caduto), ma si perde Black Powder Surge."),
    ("Contro fanteria senza scudo", "Spaccacorazze → Falciatore",
     ("Scale Armor", EMPTY, "Guisarme"),
     "Merciless: +30% precisione e danno contro unità senza scudo; Interference rallenta il bersaglio."),
    ("Secondo tank più difensivo", "Polveriera → Polveriera con scudo",
     ("Black Prince Brigandine", "Pavise Shield", "Blackbeard's Sword"),
     "Pavise invece del Trident: un po' più di sopravvivenza (Bulwark), metà del danno e niente Cold Blood."),
]


def lookup_rows(slots: dict) -> dict[tuple[str, str, str], dict]:
    return {(r["armor"], r["shield"], r["weapon"]): r for r in build_db.score_all(slots, mythic=True)}


def item_index(slots: dict) -> dict[str, dict]:
    return {i["name"]: i for items in slots.values() for i in items}


def perk_texts(slots: dict) -> dict[str, str]:
    texts = {}
    for item in item_index(slots).values():
        if item["perk"]:
            texts.setdefault(item["perk"], item["perk_description"])
        if item.get("rolled_perk"):
            texts.setdefault(item["rolled_perk"], f"[Perk casuale] {item['rolled_perk_description']}")
        if item["mythic_perk"]:
            label = "Unico" if build_db.is_unique(item) else "Mythic"
            texts[item["mythic_perk"]] = f"[{label} – {item['name']}] {item['mythic_perk_description']}"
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
    used = [n for u in UNITS for n in u[3:6] if build_db.is_unique(items.get(n, {}))]
    if len(used) != len(set(used)):
        raise ValueError(f"A unique item is used by more than one unit: {used}")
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
    lines = {0: "Dietro le linee nemiche", 1: "Prima linea", 2: "Seconda linea", 3: "Terza linea – tiratori"}
    out = []
    for line, label in lines.items():
        if line == 1:
            out.append('<div class="enemy">▲ NEMICO ▲</div>')
        tokens = "".join(f'<a class="token l{u["line"]}{" sup" if u["id"] == SUPPORT[0] else ""}" href="#u-{u["id"]}">'
                         f'<b>{e(u["id"])}</b>{e(u["nick"])}</a>' for u in units if u["line"] == line)
        out.append(f'<div class="row"><span class="rowlbl">{label}</span><div class="tokens">{tokens}</div></div>')
    return "\n".join(out)


def render_units(units: list[dict], perks: dict[str, str]) -> str:
    cards = []
    for u in units:
        r = u["row"]
        reach = f' · portata {r["range_m"]} m' if r["range_m"] else ""
        if r.get("troops") is not None:
            lost = f' ({r["troop_reduction"]:g})' if r["troop_reduction"] else ""
            reach += f' · {r["troops"]:g} uomini su {build_db.BASE_TROOP_SIZE}{lost}'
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
  <div class="meta">Attributi {attr_tags(v["row"]["required_attributes"])}<span class="muted"> · {v["row"]["troops"]:g} uomini su {build_db.BASE_TROOP_SIZE}</span></div>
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
