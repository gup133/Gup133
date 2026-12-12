"""Generate classifica_mitica.html: a self-contained, sortable ranking of tank combos
with every item at Mythic rarity (base perk + extra Mythic perk active).

Usage:  python3 build_html.py
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import build_db

HERE = Path(__file__).parent
OUTPUT = HERE / "classifica_mitica.html"
TEMPLATE = HERE / "classifica_template.html"


def perk_glossary(slots: dict[str, list[dict]]) -> dict[str, str]:
    glossary: dict[str, str] = {}
    for items in slots.values():
        for item in items:
            glossary.setdefault(item["perk"], item["perk_description"])
            if item.get("rolled_perk"):
                glossary.setdefault(item["rolled_perk"], f"[Perk casuale] {item['rolled_perk_description']}")
            if item["mythic_perk"]:
                label = "Unico" if build_db.is_unique(item) else "Mythic"
                glossary[item["mythic_perk"]] = f"[{label} – {item['name']}] {item['mythic_perk_description']}"
    return glossary


def mythic_perks_by_item(slots: dict[str, list[dict]]) -> dict[str, str | None]:
    return {i["name"]: i["mythic_perk"] for items in slots.values() for i in items}


def build_rows(slots: dict[str, list[dict]]) -> list[dict]:
    mythic = mythic_perks_by_item(slots)
    rows = build_db.score_all(slots, mythic=True)
    return [{**row, "mythic_perks": [p for p in (mythic.get(row["armor"]), mythic.get(row["shield"]),
                                                  mythic.get(row["weapon"])) if p],
             "uniq": "Con oggetti unici" if row["unique_items"] else "Solo oggetti del wiki"}
            for row in rows]


def render(rows: list[dict], glossary: dict[str, str]) -> str:
    template = TEMPLATE.read_text(encoding="utf-8")
    payload = json.dumps({"rows": rows, "perks": glossary}, ensure_ascii=False).replace("</", "<\\/")
    return (template.replace("__DATA__", payload).replace("__COUNT__", html.escape(str(len(rows))))
            .replace("__TROOPS__", str(build_db.BASE_TROOP_SIZE)))


def main() -> None:
    slots = build_db.load_items()
    OUTPUT.write_text(render(build_rows(slots), perk_glossary(slots)), encoding="utf-8")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
