# Dawn of Ages – Database combo Tank (armatura pesante + scudo + arma, oppure arma a due mani)

Fonte dati: <https://dawn-of-ages.fandom.com/wiki/Item_List> (scaricata il 2026-12-12).
Il wiki indica: *statistiche prese dalla schermata Epoch, oggetti **Legendary** a livello 5.9*.

Sono state valutate **tutte le 516 combinazioni** possibili:
- 3 armature pesanti × 9 scudi (leggeri, medi, pesanti) × 17 armi a una mano (spade, mazze, asce, Battle Spear) = 459
- 3 armature pesanti × 19 armi a due mani da mischia (spade, mazze, asce, lance), senza scudo = 57

Archi, armi da fuoco e stendardi (supporto) a due mani sono esclusi: non sono armi da tank.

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

### Oggetti Mythic (perk extra attivi) – consigliato
| | Armatura | Scudo | Arma | Punteggio | Perché |
|---|---|---|---|---|---|
| **Tank 1** | Plate Armor | Pavise Shield | **Cutlass** | 86.0 | Massima sopravvivenza (Bulwark: parata 40%, +12 resistenza dalla Cutlass) |
| **Tank 2** | Plate Armor | Pavise Shield | **Morning Star** | 84.8 | Quasi la stessa difesa, più danno e Stun; l'arma usa STR/END come armatura e scudo |

Miglior tank **a due mani**: Plate Armor + Claymore (#28, 71.8): tantissimo danno e +30 resistenza, ma senza scudo
la sopravvivenza scende a circa 61/100.

### Oggetti Legendary (solo perk base)
Tank 1: Plate Armor + Kite Shield + Cutlass (86.2) · Tank 2: Plate Armor + Kite Shield + Morning Star (84.9).

## Top 10 – Mythic

| # | Armatura | Scudo | Arma | Tank score | Sopravv. | Offesa | Block/Parry % | Res. |
|---|---|---|---|---|---|---|---|---|
| 1 | Plate Armor | Pavise Shield | Cutlass | 86.0 | 100.0 | 53.2 | 40 | 59.8 |
| 2 | Plate Armor | Pavise Shield | Morning Star | 84.8 | 91.9 | 68.2 | 40 | 46.8 |
| 3 | Plate Armor | Pavise Shield | Scimitar | 81.6 | 98.5 | 42.0 | 40 | 44.2 |
| 4 | Plate Armor | Oval Shield | Cutlass | 79.5 | 91.0 | 52.7 | 19 | 57.2 |
| 5 | Plate Armor | Pavise Shield | Mace | 79.4 | 90.2 | 54.3 | 40 | 44.2 |
| 6 | Plate Armor | Pavise Shield | War Axe | 79.3 | 90.2 | 53.8 | 40 | 44.2 |
| 7 | Plate Armor | Oval Shield | Morning Star | 78.7 | 83.5 | 67.6 | 19 | 44.2 |
| 8 | Plate Armor | Pavise Shield | Shepherds Axe | 77.8 | 90.2 | 48.8 | 40 | 44.2 |
| 9 | Plate Armor | Pavise Shield | Doloire | 77.1 | 90.2 | 46.3 | 40 | 44.2 |
| 10 | Plate Armor | Pavise Shield | Messer | 76.8 | 90.2 | 45.6 | 40 | 44.2 |

## Migliori combo a due mani – Mythic

| # | Armatura | Scudo | Arma | Tank score | Sopravv. | Offesa | Block/Parry % | Res. |
|---|---|---|---|---|---|---|---|---|
| 28 | Plate Armor | — (due mani) | Claymore | 71.8 | 60.8 | 97.5 | 20 | 70.2 |
| 84 | Almain Rivet | — (due mani) | Claymore | 64.4 | 50.2 | 97.5 | 20 | 57.2 |
| 139 | Plate Armor | — (due mani) | Rondel | 60.5 | 45.5 | 95.5 | 0 | 31.2 |
| 207 | Lamellar Armor | — (due mani) | Claymore | 56.7 | 38.2 | 100.0 | 20 | 52.0 |
| 233 | Plate Armor | — (due mani) | Zweihander | 55.4 | 50.0 | 68.0 | 25 | 31.2 |
| 254 | Plate Armor | — (due mani) | Flamberge | 54.8 | 46.9 | 73.2 | 20 | 31.2 |
| 263 | Almain Rivet | — (due mani) | Rondel | 54.2 | 36.5 | 95.5 | 0 | 18.2 |
| 312 | Plate Armor | — (due mani) | Longsword | 51.5 | 41.7 | 74.5 | 10 | 31.2 |

## Top 10 – Legendary

| # | Armatura | Scudo | Arma | Tank score | Sopravv. | Offesa | Block/Parry % | Res. |
|---|---|---|---|---|---|---|---|---|
| 1 | Plate Armor | Kite Shield | Cutlass | 86.2 | 100.0 | 54.1 | 24 | 54.6 |
| 2 | Plate Armor | Kite Shield | Morning Star | 84.9 | 91.6 | 69.4 | 24 | 41.6 |
| 3 | Plate Armor | Lantern Shield | Cutlass | 83.9 | 95.0 | 57.9 | 15 | 48.1 |
| 4 | Plate Armor | Lantern Shield | Morning Star | 82.9 | 86.7 | 74.0 | 15 | 35.1 |
| 5 | Plate Armor | — (due mani) | Claymore | 80.9 | 74.7 | 95.4 | 20 | 70.2 |
| 6 | Plate Armor | Kite Shield | Scimitar | 80.8 | 97.8 | 41.1 | 24 | 39.0 |
| 7 | Plate Armor | Round Shield | Cutlass | 79.5 | 89.3 | 56.8 | 18 | 52.0 |
| 8 | Plate Armor | Kite Shield | War Axe | 79.4 | 89.9 | 54.7 | 24 | 39.0 |
| 9 | Plate Armor | Round Shield | Morning Star | 79.0 | 81.7 | 72.7 | 18 | 39.0 |
| 10 | Plate Armor | Oval Shield | Cutlass | 78.7 | 89.4 | 53.6 | 19 | 57.2 |

## Come è calcolato il punteggio (stima)

Il gioco non pubblica le formule di danno, quindi il punteggio è un **modello ragionato**, modificabile nelle costanti in cima a `build_db.py`:

- **Sopravvivenza** = Difesa × 1/(1 − Block/Parry) × (1 + Resistenza/100) × (1 + 0.5·Evasione/100) × perk
  - Difesa = 75% media delle armature Blunt/Slash/Thrust (armatura + scudo) + 25% del tipo più debole
  - Block/Parry = parata dello scudo + parata (Parry Chance) dell'arma; con le armi a due mani conta solo la parata dell'arma
  - Resistenza = somma dei 3 oggetti; perk *Heavy* dell'armatura +30%; *Notch* (Bouche + arma Thrust) +20%
- **Offesa** = Danno × attacchi/s (−10% per *Heavy*) × (1 + Precisione/100) × critico × perforazione armatura × perk
- **Tank score** = 70% Sopravvivenza + 30% Offesa (ciascuna normalizzata: migliore = 100)
- Perk a effetto condizionale (Stun, Tanky, Lantern Flare, Bulwark, Slow but Steady, Rainproof…) hanno moltiplicatori stimati, documentati in `build_db.py`.
- `str_end_fit` indica quanti attributi richiesti dall'arma coincidono con STR/END (gli attributi di armature e scudi pesanti): più alto = build più coerente.

Note:
- La **Battle Spear** (unica lancia a una mano) richiede AGI/DEX, non STR/END, e ha danno basso: la sua miglior combo
  (Plate + Kite + Battle Spear) è solo al 47° posto. Con il **Bouche Shield** attiva il perk *Notch* (+20% precisione
  e resistenza con arma Thrust), ma resta al 109° posto.
- Nelle tabelle a due mani del wiki (spade e lance) l'intestazione ha meno colonne delle righe: è stata aggiunta
  `Charge DMG(%)` come nelle armi a una mano, e una colonna delle lance che il wiki non nomina è salvata come `Unlabeled`
  e non usata nel punteggio.
- Aggiungendo le armi a due mani, l'offesa è normalizzata sulla Claymore: per questo i punteggi delle combo a una mano
  sono più bassi di prima e Cutlass e Morning Star si sono scambiate di posto (la differenza era già minima).
- Il peso non è penalizzato nel punteggio (colonna `weight` disponibile): Plate + Pavise è la combo più pesante.
