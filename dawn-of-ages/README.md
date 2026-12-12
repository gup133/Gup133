# Dawn of Ages – Database combo Tank (armatura pesante + scudo + arma a una mano)

Fonte dati: <https://dawn-of-ages.fandom.com/wiki/Item_List> (scaricata il 2026-12-12).
Il wiki indica: *statistiche prese dalla schermata Epoch, oggetti **Legendary** a livello 5.9*.

Sono state valutate **tutte le 459 combinazioni** possibili:
3 armature pesanti × 9 scudi (leggeri, medi, pesanti) × 17 armi a una mano (spade, mazze, asce, Battle Spear).

## File

| File | Contenuto |
|---|---|
| `items.json` | Tutti gli oggetti usati (statistiche, attributi richiesti, perk e perk Mythic) |
| `tank_combos.sqlite` | Database SQLite: tabelle `items`, `combos_legendary`, `combos_mythic` |
| `tank_combos_legendary.csv` | Classifica completa con i perk base |
| `tank_combos_mythic.csv` | Classifica completa includendo i perk extra Mythic |
| `classifica_mitica.html` | **Classifica HTML ordinabile e filtrabile, con tutti gli oggetti Mythic** (apri nel browser) |
| `build_html.py` | Rigenera la pagina HTML (`python3 build_html.py`) |
| `build_db.py` | Script che calcola punteggi e rigenera database/CSV (`python3 build_db.py`) |
| `test_build_db.py` | Test (`python3 -m pytest test_build_db.py`) |

Esempio query: `sqlite3 tank_combos.sqlite "SELECT rank, armor, shield, weapon, tank_score FROM combos_legendary LIMIT 10"`

## I 2 tank consigliati

### Oggetti Legendary (perk base)
| | Armatura | Scudo | Arma | Punteggio | Perché |
|---|---|---|---|---|---|
| **Tank 1** | Plate Armor | Kite Shield | **Morning Star** | 90.9 | Miglior equilibrio: difesa altissima + Stun; l'arma usa STR/END come armatura e scudo |
| **Tank 2** | Plate Armor | Kite Shield | **Cutlass** | 90.9 | Massima sopravvivenza (100/100) grazie a +12 Resistenza della Cutlass; meno danno |

### Oggetti Mythic (perk extra attivi)
| | Armatura | Scudo | Arma | Punteggio |
|---|---|---|---|---|
| **Tank 1** | Plate Armor | Pavise Shield (Bulwark: +25% block → 40%) | Morning Star | 91.1 |
| **Tank 2** | Plate Armor | Pavise Shield | Cutlass | 90.9 |

Con il Mythic il Pavise supera il Kite grazie al perk *Bulwark*.

## Top 10 – Legendary

| # | Armatura | Scudo | Arma | Tank score | Sopravv. | Offesa | Block % | Res. |
|---|---|---|---|---|---|---|---|---|
| 1 | Plate Armor | Kite Shield | Cutlass | 90.9 | 100.0 | 69.6 | 24 | 54.6 |
| 2 | Plate Armor | Kite Shield | Morning Star | 90.9 | 91.6 | 89.3 | 24 | 41.6 |
| 3 | Plate Armor | Lantern Shield | Morning Star | 89.2 | 86.7 | 95.1 | 15 | 35.1 |
| 4 | Plate Armor | Lantern Shield | Cutlass | 88.8 | 95.0 | 74.4 | 15 | 48.1 |
| 5 | Plate Armor | Round Shield | Morning Star | 85.2 | 81.7 | 93.5 | 18 | 39.0 |
| 6 | Plate Armor | Round Shield | Cutlass | 84.4 | 89.3 | 73.1 | 18 | 52.0 |
| 7 | Plate Armor | Kite Shield | Scimitar | 84.3 | 97.8 | 52.9 | 24 | 39.0 |
| 8 | Plate Armor | Kite Shield | War Axe | 84.1 | 89.9 | 70.4 | 24 | 39.0 |
| 9 | Plate Armor | Oval Shield | Morning Star | 84.0 | 82.0 | 88.5 | 19 | 44.2 |
| 10 | Plate Armor | Buckler Shield | Morning Star | 83.7 | 80.4 | 91.5 | 15 | 35.1 |

## Top 10 – Mythic

| # | Armatura | Scudo | Arma | Tank score | Sopravv. | Offesa | Block % | Res. |
|---|---|---|---|---|---|---|---|---|
| 1 | Plate Armor | Pavise Shield | Morning Star | 91.1 | 91.9 | 89.3 | 40 | 46.8 |
| 2 | Plate Armor | Pavise Shield | Cutlass | 90.9 | 100.0 | 69.6 | 40 | 59.8 |
| 3 | Plate Armor | Pavise Shield | Scimitar | 85.5 | 98.5 | 55.0 | 40 | 44.2 |
| 4 | Plate Armor | Oval Shield | Morning Star | 85.0 | 83.5 | 88.5 | 19 | 44.2 |
| 5 | Plate Armor | Pavise Shield | Mace | 84.5 | 90.2 | 71.0 | 40 | 44.2 |
| 6 | Plate Armor | Oval Shield | Cutlass | 84.4 | 91.0 | 69.0 | 19 | 57.2 |
| 7 | Plate Armor | Pavise Shield | War Axe | 84.3 | 90.2 | 70.4 | 40 | 44.2 |
| 8 | Plate Armor | Pavise Shield | Shepherds Axe | 82.3 | 90.2 | 63.9 | 40 | 44.2 |
| 9 | Plate Armor | Pavise Shield | Messer | 81.1 | 90.2 | 59.7 | 40 | 44.2 |
| 10 | Almain Rivet | Pavise Shield | Morning Star | 81.1 | 77.6 | 89.3 | 40 | 33.8 |

## Come è calcolato il punteggio (stima)

Il gioco non pubblica le formule di danno, quindi il punteggio è un **modello ragionato**, modificabile nelle costanti in cima a `build_db.py`:

- **Sopravvivenza** = Difesa × 1/(1 − Block) × (1 + Resistenza/100) × (1 + 0.5·Evasione/100) × perk
  - Difesa = 75% media delle armature Blunt/Slash/Thrust (armatura + scudo) + 25% del tipo più debole
  - Resistenza = somma dei 3 oggetti; perk *Heavy* dell'armatura +30%; *Notch* (Bouche + arma Thrust) +20%
- **Offesa** = Danno × attacchi/s (−10% per *Heavy*) × (1 + Precisione/100) × critico × perk
- **Tank score** = 70% Sopravvivenza + 30% Offesa (ciascuna normalizzata: migliore = 100)
- Perk a effetto condizionale (Stun, Tanky, Lantern Flare, Bulwark, Slow but Steady, Rainproof…) hanno moltiplicatori stimati, documentati in `build_db.py`.
- `str_end_fit` indica quanti attributi richiesti dall'arma coincidono con STR/END (gli attributi di armature e scudi pesanti): più alto = build più coerente.

Note:
- La **Battle Spear** (unica lancia a una mano) richiede AGI/DEX, non STR/END, e ha danno basso: la sua miglior combo
  (Plate + Kite + Battle Spear) è solo al 47° posto. Con il **Bouche Shield** attiva il perk *Notch* (+20% precisione
  e resistenza con arma Thrust), ma resta al 109° posto.
- Il peso non è penalizzato nel punteggio (colonna `weight` disponibile): Plate + Pavise è la combo più pesante.
