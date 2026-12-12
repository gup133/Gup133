# Dawn of Ages – Database combo equipaggiamento

Fonte dati: <https://dawn-of-ages.fandom.com/wiki/Item_List> (scaricata il 2026-12-12).
Il wiki indica: *statistiche prese dalla schermata Epoch, oggetti **Legendary** a livello 5.9*.

**Apri `classifica_mitica.html` nel browser**: database ordinabile e filtrabile di tutte le combo, con ogni oggetto
del wiki considerato **Mythic** (perk base + perk extra Mythic) e i tuoi **15 oggetti unici** (★) presi dagli screenshot.

## Cosa contiene

4510 combinazioni (oggetti: 78 dal wiki + 15 unici):
- 14 armature (wiki 11 + Gaya Armor, Black Prince Brigandine, Janissary Armor) × 14 mani sinistre (10 scudi, Tower Shield
  compreso, + 4 armi secondarie, Trident de Montserrat compreso) × 20 armi a una mano = 3920, di cui le **doppie armi**
  sono quelle con Stiletto, Parrying Dagger, Javelin o Trident
- 14 armature × 38 armi a due mani (mischia, archi, balestre, armi da fuoco, granate) = 532
- Togakure Armor (perk unico *Infiltration*: niente scudi né armi secondarie) × (20 armi a una mano con la mano libera
  + 38 a due mani) = 58

Solo oggetti del wiki: 2596 combo (filtro *Oggetti = Solo oggetti del wiki*).

**Oggetti unici** (`unique_items.json`): trascritti dai tuoi screenshot (schermata info + schermata perk), quindi al tuo
livello di potenziamento e non a Legendary 5.9 come il wiki: per questo sono molto più forti e dominano la classifica.
- Hanno sempre attivi il perk casuale (Legendary, rerollabile), il perk base e il perk unico.
- Mani (icone L/R): solo L = mano secondaria (Tower Shield, Trident de Montserrat), L+R = due mani (Katana, Montante,
  Kai Shan Fu, Tabar Zin, Dragon Reflex Bow, Holy Grenade), nessuna icona = arma principale a una mano (Holy Lance,
  Blackbeard's Sword, Tizona).
- Danno: si usa il DPS mostrato dal gioco. Coincide con danno × attacchi/min ÷ 60 per tutti tranne la Holy Grenade
  (gioco 984, formula 252: probabilmente conta l'esplosione ad area).
- Ogni unico esiste in una copia sola: nella pagina il Tank 2 non riusa gli unici del Tank 1.

**Stendardi e armi di supporto** non sono nella classifica: la loro tabella sul wiki ha le colonne disallineate, quindi
in `items.json` ne sono salvati solo perk e attributi (usati nello schieramento per il Cappellano).

## Colonne principali della pagina HTML

| Colonna | Significato |
|---|---|
| Punteggio | Peso scelto col cursore × Sopravvivenza % + il resto × Danno % (preset Tank 70/30, Bilanciato 50/50, Danno 30/70) |
| Sopravv. % | Sopravvivenza stimata in % rispetto alla combo più resistente (= 100%) |
| Danno % | Danno stimato in % rispetto alla combo che fa più danno (= 100%) |
| Attributi richiesti | Unione degli attributi richiesti da armatura, mano sinistra e arma (passa il mouse per vederli oggetto per oggetto) |
| Block/Parry % | Parata dello scudo + Parry dell'arma e della mano sinistra (+ Bulwark/Missile Cover Mythic) |
| Gittata (m) | Portata dell'arma |

Filtri: oggetti (con unici / solo wiki), ruolo (mischia/distanza), mani, classe armatura, armatura, mano sinistra, tipo arma, arma, e
"solo combo che usano questi attributi" (es. lascia spuntati solo STR ed END).
Con *Percentuali relative alle combo filtrate* le % vengono ricalcolate sulle sole combo visibili: utile per
confrontare tra loro le armi a distanza, che fanno meno danni al secondo ma colpiscono da lontano.

## Top 10 Tank (70% sopravvivenza / 30% danno, unità da 20 uomini)

| # | Armatura | Mano sinistra | Arma | Attributi richiesti | Uomini | Sopravv. % | Danno % | Tank score |
|---|---|---|---|---|---|---|---|---|
| 1 | Gaya Armor | Tower Shield | Tizona | STR, AGI, END, DEX | 20 | 98.2 | 29.6 | 77.6 |
| 2 | Gaya Armor | Tower Shield | Holy Lance | STR, AGI, END, INT, DEX | 20 | 100.0 | 22.1 | 76.6 |
| 3 | Black Prince Brigandine | Tower Shield | Tizona | STR, END, INT, DEX | 19 | 87.8 | 37.4 | 72.7 |
| 4 | Black Prince Brigandine | Tower Shield | Holy Lance | STR, END, INT, DEX | 19 | 90.4 | 28.2 | 71.7 |
| 5 | Gaya Armor | Tower Shield | Blackbeard's Sword | STR, AGI, END, INT | 19 | 88.2 | 18.8 | 67.4 |
| 6 | Black Prince Brigandine | Tower Shield | Blackbeard's Sword | STR, END, INT, DEX | 18 | 78.0 | 23.1 | 61.6 |
| 7 | Gaya Armor | Tower Shield | Seax | STR, AGI, END, INT | 20 | 77.8 | 5.6 | 56.1 |
| 8 | Gaya Armor | Tower Shield | Shepherds Axe | STR, AGI, END | 20 | 77.8 | 5.7 | 56.1 |
| 9 | Gaya Armor | Tower Shield | Club | STR, AGI, END | 20 | 77.8 | 5.1 | 56.0 |
| 10 | Gaya Armor | Tower Shield | Arming Sword | STR, AGI, END, DEX | 20 | 77.8 | 4.8 | 55.9 |

Con un solo esemplare per unico, i due tank migliori sono **Gaya Armor + Tower Shield + Tizona** (#1) e
**Black Prince Brigandine + Trident de Montserrat + Holy Lance** (#15).

### Solo oggetti del wiki (Mythic)

| # | Armatura | Mano sinistra | Arma | Attributi richiesti | Uomini | Sopravv. % | Danno % | Tank score |
|---|---|---|---|---|---|---|---|---|
| 1133 | Plate Armor | Pavise Shield | Morning Star | STR, END | 18 | 18.4 | 6.0 | 14.7 |
| 1326 | Plate Armor | Pavise Shield | Seax | STR, AGI, END, INT | 17 | 17.1 | 4.1 | 13.2 |
| 1327 | Plate Armor | Pavise Shield | Shepherds Axe | STR, AGI, END | 17 | 17.1 | 4.2 | 13.2 |
| 1347 | Plate Armor | Pavise Shield | Club | STR, END | 17 | 17.1 | 3.8 | 13.1 |
| 1363 | Plate Armor | Pavise Shield | Arming Sword | STR, END, DEX | 17 | 17.1 | 3.5 | 13.0 |

Build solo **STR/END**: Plate Armor + Pavise Shield + **Morning Star** (#1133): con il perk
Mythic *Enormous* armatura e scudo non tolgono uomini, quindi l'unità resta a 18.

## File

| File | Contenuto |
|---|---|
| `classifica_mitica.html` | Database HTML ordinabile (oggetti Mythic + unici) |
| `schieramento.html` | Schieramento di 11 unità con le sinergie tra le combo (generato da `build_formation.py` + `schieramento_template.html`) |
| `items.json` | Tutti gli oggetti del wiki: statistiche, attributi richiesti, perk e perk Mythic |
| `unique_items.json` | I 15 oggetti unici dagli screenshot: statistiche, livelli degli attributi, perk casuale/base/unico |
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
  × (1 + 0.5·Evasione/100) × (1 + 0.5·riduzione perforazione/100) × (1 + 0.25·riduzione danni critici/100)
  × (1 + 0.15·riduzione danni ad area/100) × perk
  - Difesa = 75% media delle armature Blunt/Slash/Thrust (armatura + scudo) + 25% del tipo più debole
  - Resistenza = somma degli oggetti; perk *Heavy* +30%; *Notch* (Bouche + arma da mischia Thrust) +20%
- **Danno** = Danno × attacchi/s (−10% con *Heavy*) × (1 + 0.5·Precisione/100) × critico × perforazione armatura
  × probabilità di area × raggio di esplosione (+25% per metro) × ignora-parata × perk
  - Critico = 1 + 0.5·probabilità/100 × (1 + danno critico/100)
  - I perk che cambiano una statistica (Guarded, Fortified, Resistant +28%; Swift, Lucky Strike, Devastating, Steady
    Aim, Iron Fortress, Durable) sono applicati alla statistica; gli altri sono moltiplicatori in `perks.py`.
- **Uomini (Troop Reduction)**: molti oggetti tolgono soldati all'unità (es. Pavise −2, Holy Grenade −7). Sopravvivenza
  e danno sono calcolati per soldato e poi moltiplicati per uomini rimasti ÷ uomini dell'unità piena, perché vita e
  danno totali dell'unità scalano con gli uomini. Il wiki non dice quanti uomini ha un'unità: si usa 20
  (`BASE_TROOP_SIZE` in `build_db.py`); nella pagina HTML il numero si cambia nella casella *Uomini per unità*
  (0 = ignora la Troop Reduction). Colonne del database: `troop_reduction`, `troops`, e `survival_base`/`offense_base`
  (punteggi per soldato, prima della riduzione).
- **Correzioni dagli screenshot del giocatore** (`MYTHIC_FIXES` in `build_db.py`): il wiki non riporta il perk Mythic
  della Morning Star. Nel gioco è **Enormous**: *Troop Size will not be reduced by armor or shield* (armatura e scudo
  non tolgono uomini; resta il −2 della Morning Star). Aggiornata anche la descrizione di Stun (75% di probabilità,
  −70% evasione, parata e blocco).
- **Doppia arma**: secondo il wiki nella mano sinistra vanno solo Stiletto, Parrying Dagger e Javelin. Il loro danno è
  stimato (colonna `offhand_dps`): i pugnali colpiscono a metà del ritmo dell'arma principale (il wiki non ne dà la
  velocità d'attacco), i 3 lanci del Javelin sono distribuiti su un minuto di battaglia (costanti in `build_db.py`).

Note sui dati del wiki:
- Nelle tabelle delle spade e delle lance a due mani l'intestazione ha meno colonne delle righe: è stata aggiunta
  `Charge DMG(%)` come nelle armi a una mano, e una colonna delle lance che il wiki non nomina è salvata come
  `Unlabeled` e non usata.
