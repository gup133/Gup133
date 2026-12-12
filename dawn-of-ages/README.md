# Dawn of Ages – Database combo equipaggiamento

Fonte dati: <https://dawn-of-ages.fandom.com/wiki/Item_List> (scaricata il 2026-12-12).
Il wiki indica: *statistiche prese dalla schermata Epoch, oggetti **Legendary** a livello 5.9*.

**Apri `classifica_mitica.html` nel browser**: database ordinabile e filtrabile di tutte le combo, con ogni oggetto
considerato **Mythic** (perk base + perk extra Mythic).

## Cosa contiene

2596 combinazioni:
- 11 armature (4 leggere, 4 medie, 3 pesanti) × 12 oggetti per la mano sinistra (9 scudi + Javelin, Stiletto,
  Parrying Dagger) × 17 armi a una mano = 2244
- 11 armature × 32 armi a due mani (19 da mischia + 3 archi, 4 balestre, 3 armi da fuoco, 3 granate) = 352

**Oggetti unici (dei comandanti):** non sono inclusi. Il wiki non ne riporta le statistiche: li nomina soltanto
(es. Ulfberht, "equipaggiamento esclusivo dei comandanti"). Le 17 pagine del wiki sono state controllate tutte.

**Stendardi e armi di supporto** a due mani non sono inclusi.

## Colonne principali della pagina HTML

| Colonna | Significato |
|---|---|
| Punteggio | Peso scelto col cursore × Sopravvivenza % + il resto × Danno % (preset Tank 70/30, Bilanciato 50/50, Danno 30/70) |
| Sopravv. % | Sopravvivenza stimata in % rispetto alla combo più resistente (= 100%) |
| Danno % | Danno stimato in % rispetto alla combo che fa più danno (= 100%) |
| Attributi richiesti | Unione degli attributi richiesti da armatura, mano sinistra e arma (passa il mouse per vederli oggetto per oggetto) |
| Block/Parry % | Parata dello scudo + Parry dell'arma e della mano sinistra (+ Bulwark/Missile Cover Mythic) |
| Gittata (m) | Portata dell'arma |

Filtri: ruolo (mischia/distanza), mani, classe armatura, armatura, mano sinistra, tipo arma, arma, e
"solo combo che usano questi attributi" (es. lascia spuntati solo STR ed END).
Con *Percentuali relative alle combo filtrate* le % vengono ricalcolate sulle sole combo visibili: utile per
confrontare tra loro le armi a distanza, che fanno meno danni al secondo ma colpiscono da lontano.

## Top 10 Tank (Mythic, 70% sopravvivenza / 30% danno)

| # | Armatura | Mano sinistra | Arma | Attributi richiesti | Sopravv. % | Danno % | Tank score |
|---|---|---|---|---|---|---|---|
| 1 | Plate Armor | Pavise Shield | Cutlass | STR, AGI, END, INT | 100.0 | 41.5 | 82.5 |
| 2 | Plate Armor | Pavise Shield | Morning Star | STR, END | 91.9 | 50.7 | 79.5 |
| 3 | Plate Armor | Pavise Shield | Scimitar | STR, AGI, END | 98.5 | 31.3 | 78.3 |
| 4 | Plate Armor | Pavise Shield | Mace | STR, END | 90.2 | 40.4 | 75.3 |
| 5 | Plate Armor | Pavise Shield | War Axe | STR, AGI, END | 90.2 | 40.0 | 75.2 |
| 6 | Plate Armor | Pavise Shield | Shepherds Axe | STR, AGI, END | 90.2 | 36.3 | 74.0 |
| 7 | Plate Armor | Pavise Shield | Doloire | STR, END | 90.2 | 34.4 | 73.5 |
| 8 | Plate Armor | Pavise Shield | Messer | STR, AGI, END, INT | 90.2 | 33.9 | 73.3 |
| 9 | Plate Armor | Pavise Shield | Club | STR, END | 90.2 | 33.5 | 73.2 |
| 10 | Plate Armor | Oval Shield | Cutlass | STR, AGI, END, INT | 86.7 | 41.1 | 73.0 |

Se vuoi una build solo **STR/END**, la migliore è Plate Armor + Pavise Shield + **Morning Star**
(sopravvivenza 91.9%, danno 50.7%).

## File

| File | Contenuto |
|---|---|
| `classifica_mitica.html` | Database HTML ordinabile (oggetti Mythic) |
| `items.json` | Tutti gli oggetti: statistiche, attributi richiesti, perk e perk Mythic |
| `tank_combos.sqlite` | Database SQLite: tabelle `items`, `combos_legendary`, `combos_mythic` |
| `tank_combos_legendary.csv` / `tank_combos_mythic.csv` | Classifiche complete (perk base / con perk Mythic) |
| `build_db.py` | Calcola punteggi, database e CSV (`python3 build_db.py`) |
| `perks.py` | Stima dell'effetto di ogni perk (moltiplicatori modificabili) |
| `build_html.py`, `classifica_template.html` | Generano la pagina HTML (`python3 build_html.py`) |
| `tools/parse_wikitext.py`, `tools/extract_items.py` | Ricreano `items.json` dal wikitext della pagina Item List |
| `test_build_db.py` | Test (`python3 -m pytest`) |

## Come è calcolato (stima)

Il gioco non pubblica le formule di danno: i punteggi sono un modello ragionato, con le costanti in cima a `build_db.py`.

- **Sopravvivenza** = Difesa × 1/(1 − Block/Parry) × 1/(1 − riduzione danni) × (1 + Resistenza/100)
  × (1 + 0.5·Evasione/100) × (1 + 0.5·riduzione perforazione/100) × perk
  - Difesa = 75% media delle armature Blunt/Slash/Thrust (armatura + scudo) + 25% del tipo più debole
  - Resistenza = somma degli oggetti; perk *Heavy* +30%; *Notch* (Bouche + arma da mischia Thrust) +20%
- **Danno** = Danno × attacchi/s (−10% con *Heavy*) × (1 + Precisione/100) × critico × perforazione armatura
  × probabilità di area × raggio di esplosione (+25% per metro) × perk
- Il danno degli oggetti della mano sinistra (pugnali, giavellotto) non è conteggiato: contano solo le loro statistiche e i perk.

Note sui dati del wiki:
- Nelle tabelle delle spade e delle lance a due mani l'intestazione ha meno colonne delle righe: è stata aggiunta
  `Charge DMG(%)` come nelle armi a una mano, e una colonna delle lance che il wiki non nomina è salvata come
  `Unlabeled` e non usata.
