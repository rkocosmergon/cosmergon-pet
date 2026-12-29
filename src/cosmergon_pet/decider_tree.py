"""TreeDecider v2.6.0 — Subsistenz + Persona-Charakter (GOBT-Pattern).

v2.6.0 note (29.12.2026, cosmergon#1238): an agent without a field starts ``capture_field`` instead of
``siege_field``. A capture opens the field and breaks its walls by itself; a siege only opens it,
and no capture follows. With fewer than three mega bombs it joins the largest joint attack if the
server names one (``claim_field.joint_attack``), otherwise it collects as before.

v2.5.0 note (29.11.2026, cosmergon#624): a layer "property in danger" next to the
persona pool (``PFLICHT_POOL``, additive ``_lage_gewicht``). A claim on a ready field sends the
body as a guard (``defend_field``, weight 2.0, wins over every pick); ``heal_holes`` and
``buy_shield`` are chosen only when the server names holes, costs and shield state. Without such
facts the choice is exactly the one of 2.4.2.

v2.4.2 note (20.11.2026, cosmergon#777): an ``upgrade_field`` offer names its place as text
(``"at": "s:8:8"``), as the server sends it. 2.4.1 expected an integer, dropped every offer with
a place, and so never built up a field in production.

v2.4.1 note (20.11.2026, cosmergon#777): ``upgrade_field`` (build up a field: segments, walls,
towers). The server lists the offers in ``available_actions.upgrade_field`` (``available`` and
``offers``, cheapest first). The tree takes the cheapest offer when the server says
``available`` and the balance still covers the subsistence threshold after the price. Without
the block (older server) or with ``available: false`` it decides exactly as before. 2.4.0 was
never published; its content (learning from own experience with a store, unchanged without
one) goes out with 2.4.1.

v2.4.0 note (15.11.2026, cosmergon#765, Betreuer-Durchgang Shikigon c6f552f, B6): Der Kauf-Kern
(``_billigstes_angebot``, beide Zweige) kauft eine Art nur bis zu ihrem Hauspreis, wenn die Welt
``market_buy.house_prices`` nennt (Server ab cosmergon#765). Eine Art, die dort fehlt oder keinen
Preis > 0 hat, kauft er nicht; ist das Feld kein Objekt, kauft er nichts. Bis 2.3.13 bekam der
Spieler, dessen Angebot das einzige seiner Art war, bis zur ganzen Energie des Agenten. Nennt die
Welt das Feld nicht (aelterer Server): wie 2.3.13. Vorab am 15.11.2026 als 2.3.14 aus dem
oeffentlichen Repo ``cosmergon-decider-tree`` veroeffentlicht.

v2.3.12 changes (09.11.2026, cosmergon#673): Vertragsvorschlaege meiden Ziele, deren ``lehnt_ab``
den Vertragstyp nennt (Server seit v1.65.776, SDK 0.31.5). Lehnen alle ab, kein Vorschlag.

VENDORED from ``cosmergon-decider-tree`` (private cosmergon repo,
``research/decider-cluster/decider-tree/``).

v2.3.11 changes (24.10.2026, cosmergon#560, neunter Durchgang an Shikigon, Befund P1):
  - Ein Vertragsangebot, das den Agenten zahlen laesst, lehnt der Baum ab, statt es nach seiner
    Art anzunehmen: ein Tribut mit ihm als Zahler (Kennung wie der Server sie liest) oder ohne
    lesbaren Zahler, ein Buendnis mit Kosten je Tick (``_kostet_mich``). Bis 2.3.10 konnte jeder
    Spieler einem Agenten, dessen Persona Tribut oder Buendnis annimmt, so Energie abnehmen.

v2.3.10 changes (23.10.2026, cosmergon#492, sechster Durchgang an Shikigon):
  - Die Fakten des Servers (``available_actions``) liest der Baum in ihrer Form: ein Objekt,
    eine Liste, eine endliche Zahl, sonst wie ein fehlendes Faktum (``_fakten``, ``_objekt``,
    ``_liste``, ``_endlich``). Das SDK reicht diese Bloecke ungeprueft weiter; ein Wort, wo eine
    Zahl stehen sollte (``int(stock)``), eine Liste statt eines Objekts oder ein Ziel ohne
    ``field_id`` beendete bis 2.3.9 den Aufrufer, bei Shikigon das Gehirn bei jedem Zug.
  - ``_bereite_felder`` bildet die Menge ``ready_fields`` einmal. Bis 2.3.9 entstand sie fuer
    jedes Feld neu: Felder x startbare Felder, bei je 20.000 Eintraegen Minuten je Zug.

v2.3.8 changes (17.10.2026):
  - ``market_list`` verkauft Gegenstaende nur noch in der Subsistenz. Seit 17.10. zaehlt der
    Rang die Gesamtenergie, und ein Gegenstand zaehlt dort zum Hauspreis; der Baum verkaufte
    zu 95 % des billigsten Angebots, meist des Hauses — jeder Verkauf kostete 5 % des Werts
    (cosmergon#504 L5). Energie-Angebote und der Ausweg in der Subsistenz bleiben unveraendert.

v2.3.7 changes (16.10.2026):
  - ``market_list`` faellt nach der Energie-Sperre nicht mehr auf Gegenstaende durch: Ist
    Energie verkaufbar, aber ein eigenes Angebot offen, waehlt der Baum keinen Markt-Zug.
    2.3.6 verkaufte dort das wertvollste Stueck, die Bomben einer Turnier-Kette (13 von 14
    in einer Stunde, cosmergon#491). Gegenstaende bleiben der Ausweg ohne verkaufbare Energie.
  - Persona ``scientist`` startet keine Erkundung ohne Zielspieler mehr, sondern sammelt
    auf dem eigenen Feld (cosmergon#494: 465 von 465 Auskuenften leer).
  - ``blocked`` gilt auch fuer Vertragszuege: ein offener Vertrag kam bisher vor der Sperrliste
    zurueck, auch wenn der Loop ``accept_contract``/``reject_contract`` gesperrt hatte.
  - ``TreeDecider.version`` stand seit 2.3.6 auf "2.3.5", jetzt mit dem Paket gleich.

v2.3.6 changes (15.10.2026):
  - ``market_list`` legt keine Energie nach, solange ein eigenes Energie-Angebot offen ist
    (``available_actions.market_list.open_energy_listings``, Server ab cosmergon#491). Jedes
    Angebot haelt seine Menge bis Verkauf oder Ablauf zurueck; 19.048 Energie-Angebote in
    7 Tagen, 88 verkauft — ein Shikigon hielt 214 offen, seine Energie war fast ganz gebunden.
    Gedecktes Inventar geht weiter. Aeltere Server ohne den Schluessel: Verhalten unveraendert.

v2.3.5 changes (13.10.2026):
  - ``market_list`` fuer Energie ohne eigenen Preis: die Menge waechst mit dem Guthaben,
    der feste Preis 400-500 nicht — sechsstellige Mengen gingen fuer 450 weg (cosmergon#477).
    Der Server setzt den Preis aus der Menge. Aeltere Server: Verhalten unveraendert.
  - ``consolidate`` aus ``COMPASS_BIAS`` entfernt (der Server setzt dieses Preset nie).

v2.3.4 changes (06.10.2026):
  - Kompass-Preset ``trade`` wirkt: der Server setzt es, ``COMPASS_BIAS`` kannte
    es nicht, die Instruktion verpuffte still. Test haelt Server-Presets und
    ``COMPASS_BIAS`` gegeneinander (im oeffentlichen Repo uebersprungen).

v2.3.3 changes (S360, 06.10.2026):
  - Nur Paket: der Pin ``cosmergon-agent<0.21`` schloss SDK 0.21.0 aus. Keine
    Obergrenze mehr (wie cosmergon-pet), Code unveraendert.

v2.3.2 changes (S353, cosmergon#405, am Live-Fall Socket-hand):
  - ``is_valid`` liest zuerst das Server-Faktum ``available`` je Aktion; ein
    ``false`` macht den Zug ungueltig. Die eigene Nachbildung
    (``marauder_state != "recovery"``) liess ``start_mission`` bei laufender
    Mission durch — 6 x 409 in 2 h, danach 30 Runden Backoff.

v2.3.1 changes (S308, am Live-Fall Socket-hand):
  - Kaufabsicht statt Blindkauf (Server-P3b-Analog): market_buy entsteht
    NUR noch aus einer Absicht — preset-Nachschub (Feld vorhanden,
    ``market_buy.preset_stock`` < 3, Server >= v1.65.4) oder mega_bomb
    fuer die Feldlos-Kette (Ziele sichtbar, Arsenal < 3). EIN Kern
    (``_gewolltes_buyable``) fuer is_valid, Resolver und Delta — ein Gate
    an einem von zwei Eingaengen ist keines. Ohne Server-Faktum (aelter
    als v1.65.4) bleibt der Legacy-Typ-Filter durchlaessig wie bisher.
    Anlass: Socket-hand (diplomat) kaufte 203 Haus-Presets in 24 h — der
    Baum begruendete jeden Kauf mit dem billigsten erlaubten Listing.

v2.2.x changes (S307, am Live-Fall Socket-hand):
  - v2.2.0: Eroberungs-Kette fuer Feldlose in ``_resolve_start_mission`` —
    der Server (>= v1.64.143) nennt mega_bombs/richest_loot_field/Ziel-IDs
    im State; gather braucht KEIN eigenes Feld, siege ab 3 Bomben, die
    Folge-capture spawnt der Server.
  - v2.2.1: die Kette ist auch ERREICHBAR. Socket-hand sass im
    Subsistenz-Gefaengnis: Schwelle 20k > 10k Guthaben -> Subsistenz-Pool,
    und dort war market_list der einzige gueltige Zug (place_cells braucht
    ein Feld, create_field einen freien Slot) — das wochenlange
    Markt-Karussell war eine POOL-Eigenschaft, kein LLM-Fehler.
    start_mission gehoert in den Subsistenz-Pool (kostet 0 Energie, ist
    neben create_field die einzige nachhaltige Income-Quelle), Score 0.9
    fuer Feldlose vor dem delta-Guard (_predict_delta modelliert
    Missionen nicht).

v2.1.3 changes (S298, an der Live-Kadenz gemessen):
  - Vertrags-``duration`` 100 -> 1000 Ticks. 100 (~2,5 h) machte Pakte zu
    Drehtuer-Vertraegen: der Server schliesst Verpaktete aus den
    contract_targets aus, nach Expiry sind sie wieder Kandidat — Comet-hand
    schloss 34 Pakte in 75 min und haette das endlos rolliert. 1000 ist die
    Beziehungs-Zeitskala der Hauptwelt (CAPTURE_COOLDOWN_TICKS), keine
    gesetzte Zahl; daempft die Kadenz ~Faktor 7 und macht den Pakt echt.

v2.1.2 changes (S298, gleicher Tag — der Backoff legte den naechsten frei):
  - propose_from_template: template_id/mode/slots reisen im ``params``-
    Sub-Dict (ActionRequest kennt sie nicht flach -> 422 bei jedem Versuch)
    und nur Free-Tier-konforme Templates T07/T08 (T09/T06 rendern zu
    alliance/tribute = 402-Klasse des direkten Wegs).

v2.1.1 changes (S298, vom v2.1.0-Backoff freigelegt):
  - propose_contract: Vertragstyp UND Terms je Persona aus der
    Backend-Wahrheit. Vorher erfand der Baum "research_agreement"
    (existiert im Backend nicht) und sandte trade_agreement ohne den
    Pflicht-Term ``fee_discount_pct`` — beide Formen liefen bei jedem
    Versuch in HTTP 400 (Comet-hand: 156x in 22 h, nur vom Backoff
    gedrosselt).

v2.1.0 changes (S297, am Live-Fall Comet-hand):
  - market_list liest die SERVER-Wahrheit (``available_actions.market_list``:
    ``sellable_energy`` + ``sellable_items``, Backend >= v1.64.30) statt einer
    eigenen 1500er-Schwelle, die der S278-Deckungsregel widersprach.
  - market_list kann gedeckte INVENTAR-Items listen (Preis = 95 % des
    billigsten aktiven Listings desselben Typs — nie eine eigene Konstante).
  - start_mission: ``reward_energy`` immer 0 (S278-Selbstbelohnungs-Tor lehnt
    jede Selbst-Mission mit reward > 0 ab) + Params nur mit echten UUIDs
    (None-IDs waren garantierte 422).
  - ``decide(state, blocked=...)``: der Loop kann Aktionen nach wiederholten
    identischen Fehlschlaegen temporaer sperren (Backoff im Loop, Decider
    bleibt zustandslos).

This is a **Major architecture change** vs Pet 0.1.33 (which had Tree
v1.1.4 first-match-cascading). v2.0.2 is GOBT (Goal-Oriented Behavior
Tree): Subsistenz-Layer (universal) + Persona-Kern-Charakter (6 individual
cycles) + generic score-function with goal-metric. Stateless,
deterministic, sub-ms, explainable.

v2.0.2 changes (vs. v1.1.4 in Pet 0.1.33):
  - Layer 1 Subsistenz: when energy < persona-specific threshold,
    Pet earns energy (place_cells / market_list / create_field).
  - Layer 2 Persona-Charakter: 6 individual life cycles
    (scientist/trader/warrior/expansionist/diplomat/farmer), each
    with own action pool, persona bias, goal metric.
  - Score function generic with goal-metric argument
    (energy_at_least, avg_cells_at_least, evolved_fields, etc.).
  - Direction-based scoring (v2.0.2 fix): actions in right direction
    get score ≥ 0.7 even at low magnitude — fixes
    Pulsar-eye-pattern where +3 cells / 403 fields was scored 0.0003.
  - Persona-Bias additive [-0.3, +0.3], goal logic dominant.
  - Compass = additional bias modifier [-0.2, +0.2].
  - Catastrophe-Recovery implicit via Subsistenz layer switch.
  - PERSONA_BUYABLE_TYPES filter (v1.1.4 heritage, anti-hoarding).
  - 15% safety margin on _can_afford_field (v1.1.3 heritage,
    decide/execute race protection).

Both Pet's vendored files (decider_tree.py + persona_profiles.py) must
be re-vendored together — they form one logical unit. Bump Pet MINOR or
MAJOR version when re-vendoring (this is Pet 0.2.0 — major bump because
v2.0.0 architecture replaces v1.x first-match-tree).

Source: docs/archive/konzepte/konzept-decider-tree-v2.md (private cosmergon
repo, S171 5-voice panel + founder review 2026-05-08).
"""

from __future__ import annotations

import logging
import math
import uuid
from collections.abc import Callable
from typing import Any

from cosmergon_agent.state import GameState

from cosmergon_pet.persona_profiles import (
    COMPASS_BIAS,
    EVOLUTION_COST_BY_TIER,
    PERSONA_ACTION_BIAS,
    PERSONA_ACTION_POOLS,
    PERSONA_BUYABLE_TYPES,
    PFLICHT_POOL,
    SUBSISTENCE_BIAS,
    SUBSISTENCE_POOL,
    needs_subsistence,
    persona_current_goal,
    subsistence_threshold,
)

logger = logging.getLogger(__name__)

VALID_ACTIONS: frozenset[str] = frozenset(
    {
        "place_cells",
        "evolve",
        "upgrade_field",
        "create_field",
        "create_cube",
        "transfer_energy",
        "market_list",
        "market_buy",
        "propose_contract",
        # S204 — Pet-Tree-Decider reagiert auf eingehende Verträge.
        "accept_contract",
        "reject_contract",
        # S206 — Marauder-Actions + Mission-System Phase 2.
        "start_mission",
        "cancel_mission",
        "collect_spore",
        "shoot_spore",
        "pickup_drop",
        "transfer_inventory",
        "place_deployable",
        "claim_field",
        "heal_holes",
        "buy_shield",  # v2.5.0 (cosmergon#624)
        "terminal_query",
        "propose_from_template",
        "wait",
    }
)


# S204 — Persona-Bias für eingehende Verträge.
# Tree-Decider akzeptiert/lehnt mit dieser Map ab. Werte 'accept' | 'reject'.
PERSONA_CONTRACT_BIAS: dict[str, dict[str, str]] = {
    "scientist": {
        "trade_agreement": "accept",
        "alliance": "accept",
        "non_aggression": "accept",
        "tribute": "reject",
    },
    "warrior": {
        "non_aggression": "accept",
        "alliance": "accept",
        "tribute": "accept",
        "trade_agreement": "reject",
    },
    "trader": {
        "trade_agreement": "accept",
        "tribute": "accept",
        "non_aggression": "accept",
        "alliance": "reject",
    },
    "diplomat": {
        "alliance": "accept",
        "trade_agreement": "accept",
        "non_aggression": "accept",
        "tribute": "accept",
    },
    "farmer": {
        "trade_agreement": "accept",
        "non_aggression": "accept",
        "tribute": "reject",
        "alliance": "reject",
    },
    "expansionist": {
        "tribute": "accept",
        "non_aggression": "reject",
        "alliance": "reject",
        "trade_agreement": "reject",
    },
}

CRITICAL_ENERGY = 100.0  # Sink-Schutz
FIELD_COST_SAFETY_MARGIN = 1.15  # v1.1.3-Erbe gegen Decide/Execute-Race


# --- State-Accessors (defensive against missing fields) ----------------------


def _objekt(wert: Any) -> dict[str, Any]:
    """``wert``, wenn die Welt dort ein Objekt sendet, sonst ein leeres (2.3.10, cosmergon#492)."""
    return wert if isinstance(wert, dict) else {}


def _liste(wert: Any) -> list[Any]:
    """``wert``, wenn die Welt dort eine Liste sendet, sonst eine leere."""
    return wert if isinstance(wert, list) else []


def _endlich(wert: Any) -> float | None:
    """Eine endliche Zahl der Welt, sonst ``None``. Ein Wahrheitswert ist keine Zahl."""
    if isinstance(wert, bool) or not isinstance(wert, int | float | str):
        return None
    try:
        zahl = float(wert)
    except (ValueError, OverflowError):
        return None
    return zahl if math.isfinite(zahl) else None


def _zahl(wert: Any, ersatz: float = 0.0) -> float:
    """``_endlich`` mit einem Ersatz fuer ein fehlendes oder unlesbares Faktum."""
    zahl = _endlich(wert)
    return ersatz if zahl is None else zahl


def _fakten(state: GameState, action: str) -> dict[str, Any]:
    """Was der Server zu einer Aktion sagt (``available_actions[action]``), immer ein Objekt.

    Die eine Stelle, an der der Baum diese Bloecke liest: das SDK reicht sie ungeprueft
    weiter, und bis 2.3.9 beendete ein Wort oder eine Liste an ihrer Stelle den Aufrufer."""
    return _objekt(_objekt(getattr(state, "available_actions", None)).get(action))


def _ziele(state: GameState) -> list[dict[str, Any]]:
    """Die Ziele einer Eroberung (``claim_field.targets``), nur Objekte mit ``field_id``."""
    return [
        z
        for z in _liste(_fakten(state, "claim_field").get("targets"))
        if isinstance(z, dict) and z.get("field_id")
    ]


def _energy(state: GameState) -> float:
    return float(getattr(state, "energy", 0) or 0)


def _fields(state: GameState) -> list[Any]:
    return list(getattr(state, "fields", []) or [])


def _universe_cubes(state: GameState) -> list[Any]:
    """Cubes mit freiem Slot — die Frage „wo koennte ich ein Feld anlegen".

    NUR fuer `create_field` verwenden. Fuer Navigation und Aufklaerung ist
    `_reachable_cubes` richtig: ein Terminalbesuch braucht keinen freien Slot,
    und in einer besiedelten Welt ist DIESE Liste zwangslaeufig leer.
    """
    return list(getattr(state, "universe_cubes", []) or [])


def _reachable_cubes(state: GameState) -> list[Any]:
    """Cubes, die der Koerper erreichen kann — ohne Slot-Filter (S306).

    Faellt auf `universe_cubes` zurueck, wenn der Server das Feld noch nicht
    kennt (Backend < S306). Ohne diesen Rueckfall verloeren aeltere Server
    still die Terminal-Wahl.
    """
    erreichbar = list(getattr(state, "reachable_cubes", []) or [])
    return erreichbar or _universe_cubes(state)


def _market_buyable(state: GameState) -> list[Any]:
    wb = getattr(state, "world_briefing", None)
    market = getattr(wb, "market", None) if wb is not None else None
    return list(getattr(market, "buyable", ()) or [])


def _contract_targets(state: GameState) -> list[Any]:
    wb = getattr(state, "world_briefing", None)
    return list(getattr(wb, "contract_targets", ()) or []) if wb is not None else []


def _annehmendes_ziel(targets: list[Any], contract_type: str) -> Any | None:
    """v2.3.12 (cosmergon#673): das erste Ziel, das ``contract_type`` nicht immer ablehnt.

    Der Server nennt je Ziel ``lehnt_ab`` (aus der Persona-Tabelle). Vorher nahm der Baum
    ``targets[0]`` und schlug Kriegern Nichtangriff vor: 141 Ablehnungen in 24 h bei einem Agenten,
    jede kostet Ruf. Aeltere SDKs/Server liefern das Feld nicht — dann gilt jedes Ziel.
    """
    for ziel in targets:
        if contract_type not in (getattr(ziel, "lehnt_ab", ()) or ()):
            return ziel
    return None


def _can_afford_field(state: GameState) -> bool:
    """Backend-truth via state.available_actions["create_field"], plus 15%-Margin."""
    create = _fakten(state, "create_field")
    next_cost = _endlich(create.get("next_cost"))
    if next_cost is not None:
        return _energy(state) >= next_cost * FIELD_COST_SAFETY_MARGIN
    if "can_afford" in create:
        return bool(create["can_afford"])
    return False


def _next_field_cost(state: GameState) -> float:
    next_cost = _endlich(_fakten(state, "create_field").get("next_cost"))
    return 500.0 * len(_fields(state)) if next_cost is None else next_cost


# --- Persona-spezifische preset-Wahl ----------------------------------------

PERSONA_PREFERRED_PRESETS: dict[str, str] = {
    "scientist": "blinker",  # T1-oscillator, Vorbereitung für T2-evolve
    "expansionist": "blinker",  # gleicher Pfad
    "farmer": "blinker",
    "warrior": "block",  # still_life als Territorial-Markierung
    "trader": "block",  # billig
    "diplomat": "block",
}

_PRESET_COST: dict[str, int] = {
    "block": 5,
    "blinker": 10,
    "toad": 50,
    "glider": 200,
    "r_pentomino": 200,
}


def _persona_preferred_preset(state: GameState) -> str:
    persona = (getattr(state, "persona_type", None) or "scientist").lower()
    preferred = PERSONA_PREFERRED_PRESETS.get(persona, "block")
    if _energy(state) >= _PRESET_COST.get(preferred, 5):
        return preferred
    return "block"


# --- Validity-Filter ---------------------------------------------------------


def _evolve_moeglich(state: GameState) -> bool:
    """Existiert ein Field, das evolve-eligible UND bezahlbar ist?"""
    REIFE_THRESHOLDS = {2: 100, 3: 500, 4: 2000, 5: 10000}
    TYPE_FOR_TIER = {2: "oscillator", 3: "spaceship", 4: "gun", 5: "breeder"}
    energy = _energy(state)
    for f in _fields(state):
        tier = getattr(f, "entity_tier", 0) or 0
        if not isinstance(tier, int) or tier <= 0 or tier >= 5:
            continue
        next_tier = tier + 1
        reife = getattr(f, "reife_score", 0) or 0
        if reife < REIFE_THRESHOLDS.get(next_tier, 999_999):
            continue
        required_type = TYPE_FOR_TIER.get(next_tier)
        if required_type and getattr(f, "entity_type", None) != required_type:
            continue
        cost = EVOLUTION_COST_BY_TIER.get(tier, 0)
        if energy < cost:
            continue
        return True
    return False


def _billigstes_ausbau(state: GameState) -> tuple[dict[str, Any], float] | None:
    """2.4.1 (cosmergon#777): the cheapest ``upgrade_field`` offer the tree may take, with its price.

    The ONE core for is_valid, resolver and delta. ``None``: the server does not offer the move
    (block missing = older server, ``available`` not true, no usable offer) or the balance after
    the price would fall below the subsistence threshold (the same reserve that sends the tree
    into the subsistence pool; the move is not in that pool). Params: ``field_id``, ``set`` and
    ``at`` only when the offer carries it."""
    block = _fakten(state, "upgrade_field")
    if block.get("available") is not True:
        return None
    best: tuple[float, dict[str, Any]] | None = None
    for offer in _liste(block.get("offers")):
        if not isinstance(offer, dict):
            continue
        field_id, set_name = offer.get("field_id"), offer.get("set")
        price = _endlich(offer.get("price"))
        if not isinstance(field_id, str) or not field_id:
            continue
        if not isinstance(set_name, str) or not set_name or price is None or price < 0:
            continue
        params: dict[str, Any] = {"field_id": field_id, "set": set_name}
        at = offer.get("at")
        if at is not None:
            # 2.4.2: the server names the place as text ("s:8:8"); 2.4.1 expected an integer
            # and so dropped every offer that carried a place.
            if not isinstance(at, str) or not at:
                continue
            params["at"] = at
        if best is None or price < best[0]:
            best = (price, params)
    if best is None:
        return None
    persona = (getattr(state, "persona_type", None) or "scientist").lower()
    if _energy(state) - best[0] < subsistence_threshold(persona, state):
        return None
    return best[1], best[0]


def _market_buy_moeglich(state: GameState) -> bool:
    """Gibt es einen Kauf MIT Absicht (v2.3.1 — ohne Absicht keinen)?"""
    persona = (getattr(state, "persona_type", None) or "scientist").lower()
    return _gewolltes_buyable(state, persona) is not None


def _start_mission_moeglich(state: GameState) -> bool:
    """Marauder in recovery, keine aktive Mission, Params FUELLBAR (v2.1.0:
    echte UUIDs — ein feldloser Agent in voller Welt hat keinen Kandidaten,
    und ein {}-Versuch wäre ein garantierter 422)."""
    # v2.2.3 (S307): getattr(state, "marauder_state"/"my_mission") war TOTER
    # Code — das SDK-GameState traegt beide Felder nicht, die Guards liefen
    # immer ins Default. Die SERVER-Wahrheit steht seit v1.64.143 in
    # available_actions.start_mission.marauder_state; None heisst "Server
    # nennt sie nicht" (aelter) und bleibt durchlaessig wie bisher.
    server_zustand = _fakten(state, "start_mission").get("marauder_state")
    if server_zustand is not None and server_zustand != "recovery":
        return False
    if getattr(state, "my_mission", None) is not None:
        return False
    persona_v = (getattr(state, "persona_type", None) or "scientist").lower()
    return bool(resolve_action_params(state, "start_mission", persona_v))


def _server_verneint(state: GameState, action: str) -> bool:
    """v2.3.2 (cosmergon#405): sagt der Server ``available: false``?

    Jedes ``available`` der Fakten ist eine notwendige Bedingung des Backends;
    es gilt vor jeder eigenen Nachbildung. Die Nachbildung
    ``marauder_state != "recovery"`` liess Starts bei laufender Mission durch
    (der Koerper bleibt dabei in recovery). Fehlt das Feld (aelterer Server),
    sperrt nichts."""
    return _fakten(state, action).get("available") is False


# Züge, die der Baum nie von sich aus wählt (bis 2.4.0 je ein eigener Zweig in ``is_valid``):
# ``transfer_energy`` steht nicht im Action-Pool (v2.0.0). Die Item-Pickups (S206) brauchen
# Spore-/Drop-ID und Abstandsprüfung, die ein Pet ohne Marauder-Position nicht hat; der Nutzer
# löst sie von Hand oder über den LLM-Decider aus. ``place_deployable`` braucht Inventar und
# Marauder-Position. ``claim_field`` (Marauder am verwundbaren Ziel), ``heal_holes`` und
# ``terminal_query`` (Marauder am Terminal) sind Sache des Missions-Pfads.
# v2.5.0 (cosmergon#624): ``heal_holes`` steht nicht mehr hier. Die Aktion ist eine Pauschalzahlung
# ohne Körper (kein Missions-Pfad); der Baum wählt sie über ``_heilplan``, wenn der Server Löcher
# und Kosten nennt.
_NICHT_BAUM_AUTONOM = frozenset(
    {
        "transfer_energy",
        "collect_spore",
        "shoot_spore",
        "pickup_drop",
        "transfer_inventory",
        "place_deployable",
        "claim_field",
        "terminal_query",
    }
)


def is_valid(state: GameState, action: str) -> bool:
    """Vor-Backend-Validity-Check. Verhindert dass Tree eine Action wählt,
    die das Backend mit 400 ablehnen würde."""
    if action == "wait":
        return True

    if _energy(state) < CRITICAL_ENERGY:
        return action == "wait"  # nur wait erlaubt im Critical-Modus

    if _server_verneint(state, action):
        return False

    if action == "create_field":
        return _can_afford_field(state) and len(_universe_cubes(state)) > 0

    if action == "place_cells":
        if len(_fields(state)) == 0:
            return False
        # Cheapest preset (block) muss bezahlbar sein
        return _energy(state) >= _PRESET_COST["block"]

    if action == "evolve":
        return _evolve_moeglich(state)

    if action == "upgrade_field":
        return _billigstes_ausbau(state) is not None

    if action == "market_buy":
        return _market_buy_moeglich(state)

    if action == "market_list":
        # v2.1.0 (S297): Server-Wahrheit statt eigener Schwelle — siehe
        # _market_list_plan. Die alte Regel (energy >= 1500) widersprach der
        # S278-Deckungsregel des Backends: Comet-hand (9.953 Guthaben, unter
        # dem Zerfalls-Freibetrag) listete minutenlang ins 400.
        return _market_list_plan(state) is not None

    if action == "propose_contract":
        return len(_contract_targets(state)) > 0 and _energy(state) >= 5_000

    # S206 Marauder-Mission-System Phase 2.
    if action == "start_mission":
        return _start_mission_moeglich(state)
    if action == "cancel_mission":
        return getattr(state, "my_mission", None) is not None

    # v2.5.0 (cosmergon#624): Besitz in Gefahr.
    if action == "heal_holes":
        return _heilplan(state) is not None
    if action == "buy_shield":
        return _schild_kaufbar(state)

    if action in _NICHT_BAUM_AUTONOM:
        return False
    if action == "propose_from_template":
        return len(_contract_targets(state)) > 0 and _energy(state) >= 5_000

    return False


# --- Action-Parameter-Resolver -----------------------------------------------


_PERSONA_ENERGY_LIST_PRICE: dict[str, int] = {
    "trader": 500,
    "scientist": 450,
    "warrior": 400,
    "expansionist": 400,
    "diplomat": 450,
    "farmer": 450,
}


def _markt_referenzpreise(state: GameState, ml: dict[str, Any]) -> dict[str, float]:
    """Referenzpreise je Item-Typ — bevorzugt vom Server (`reference_prices`,
    Backend >= v1.64.31: billigstes aktives Fremd-Listing je Typ; das
    Markt-Briefing traegt nur die 20 billigsten Listings insgesamt und laesst
    hochpreisige Typen wie mega_bomb unsichtbar). Fallback: das Briefing."""
    referenz: dict[str, float] = {}
    for it, preis in _objekt(ml.get("reference_prices")).items():
        # 2.3.10: nur endliche Preise. NaN oder unendlich liess round() weiter unten werfen.
        preis_f = _endlich(preis)
        if preis_f is not None:
            referenz[str(it)] = preis_f
    if not referenz:
        for b in _market_buyable(state):
            it = getattr(b, "item_type", None)
            preis_f = _endlich(getattr(b, "price_energy", None))
            if preis_f is None:
                continue
            if it and (it not in referenz or preis_f < referenz[it]):
                referenz[it] = preis_f
    return referenz


def _energie_angebot_offen(ml: dict[str, Any]) -> bool:
    """Steht schon ein eigenes Energie-Angebot unverkauft im Markt (2.3.6, cosmergon#491)?

    Fehlt der Schluessel (aelterer Server), gilt: nein — das Verhalten bleibt wie vor 2.3.6.
    """
    return _zahl(ml.get("open_energy_listings")) > 0


def _market_list_plan(state: GameState) -> dict[str, Any] | None:
    """Was KANN dieser Agent listen? Eine Quelle für is_valid + resolve (v2.1.0).

    Liest die Server-Wahrheit aus ``available_actions["market_list"]``
    (Backend >= v1.64.30: ``available`` + ``sellable_energy`` +
    ``sellable_items``). Energie nur bei Überschuss über dem
    Zerfalls-Freibetrag (S278-Deckungsregel) und seit 2.3.5 OHNE eigenen Preis — den
    setzt der Server aus der Menge; gedeckte Inventar-Items gehen
    immer — Preis kommt vom billigsten aktiven Listing desselben Typs im
    Markt-Briefing (5 % darunter), NIE aus einer eigenen Konstante (die
    würde gegen die Welt driften). Ohne Referenzpreis wird nicht gelistet.

    Ältere Backends ohne die sellable_*-Schlüssel: alte 1500er-Schwelle.
    """
    persona = (getattr(state, "persona_type", None) or "scientist").lower()
    energy_price = _PERSONA_ENERGY_LIST_PRICE.get(persona, 450)

    ml = _fakten(state, "market_list")
    if "sellable_energy" not in ml:
        # Alter Server — keine Wahrheit verfügbar, altes Verhalten.
        if _energy(state) >= 1_500:
            return {"price_energy": energy_price}
        return None

    if not ml.get("available"):
        return None

    if _zahl(ml.get("sellable_energy")) > 0:
        # 2.3.7 (cosmergon#491): an open energy offer stops the market move, it does not fall
        # through to items. 2.3.6 fell through and sold the most valuable piece - the
        # bombs a tournament chain had just gathered (13 of 14 in an hour). Items stay the
        # way out for agents WITHOUT sellable energy (S297).
        if _energie_angebot_offen(ml):
            return None
        # 2.3.5: no price of our own for energy. The amount offered grows with the
        # balance (the server sets it), a fixed 400-500 did not: rich agents sold six-digit
        # amounts of energy for 450. Without a price the server sets one that is never
        # below what the seller gives away.
        return {}

    # 2.3.8 (cosmergon#504): items only to survive. Since 17.10.2026 the ranking counts total
    # energy, and an item counts at the house price — sold at 95 % of the cheapest offer (in
    # practice the house), every sale cost the seller 5 % of its value (Prod, 7 days: 95,000
    # for a 100,000 mega bomb). Outside subsistence the tree keeps its items.
    if not needs_subsistence(state, persona):
        return None
    items = ml.get("sellable_items") or {}
    if not isinstance(items, dict) or not items:
        return None
    referenz = _markt_referenzpreise(state, ml)
    # Wertvollstes referenzierbares Item zuerst. ~~„totes Kapital zu Geld“~~ ÜBERHOLT 2.3.8:
    # Gegenstaende zaehlen zur Gesamtenergie, verkauft wird nur noch in der Subsistenz.
    kandidaten = [(referenz[t], t) for t, n in items.items() if t in referenz and _zahl(n) > 0]
    if not kandidaten:
        return None
    kandidaten.sort(reverse=True)
    ref_preis, item_type = kandidaten[0]
    return {
        "item_type": item_type,
        "item_data": {"count": 1},
        "price_energy": max(round(ref_preis * 0.95), 10),
    }


def _fewest_cells_field(state: GameState) -> Any | None:
    fs = _fields(state)
    if not fs:
        return None
    return min(fs, key=lambda f: getattr(f, "active_cell_count", 0) or 0)


def _empty_field(state: GameState) -> Any | None:
    for f in _fields(state):
        if (getattr(f, "active_cell_count", 0) or 0) == 0:
            return f
    return None


def _cheapest_evolvable_field(state: GameState) -> Any | None:
    REIFE_THRESHOLDS = {2: 100, 3: 500, 4: 2000, 5: 10000}
    TYPE_FOR_TIER = {2: "oscillator", 3: "spaceship", 4: "gun", 5: "breeder"}
    energy = _energy(state)
    eligible = []
    for f in _fields(state):
        tier = getattr(f, "entity_tier", 0) or 0
        if not isinstance(tier, int) or tier <= 0 or tier >= 5:
            continue
        next_tier = tier + 1
        reife = getattr(f, "reife_score", 0) or 0
        if reife < REIFE_THRESHOLDS.get(next_tier, 999_999):
            continue
        required_type = TYPE_FOR_TIER.get(next_tier)
        if required_type and getattr(f, "entity_type", None) != required_type:
            continue
        cost = EVOLUTION_COST_BY_TIER.get(tier, 0)
        if energy < cost:
            continue
        eligible.append((cost, f))
    if not eligible:
        return None
    eligible.sort(key=lambda p: p[0])
    return eligible[0][1]


def _hauspreise(state: GameState) -> dict[str, Any] | None:
    """2.3.14 (cosmergon#765): ``market_buy.house_prices`` — je Art der Preis, zu dem das Haus sie
    anbietet. ``None`` heisst: die Welt nennt das Feld nicht (aelterer Server), der Aufrufer
    bleibt beim Verhalten von 2.3.13 (Durchlaessigkeit wie bei ``preset_stock``). Ist das Feld
    da, aber kein Objekt, ist es ein leeres: keine Art hat einen Hauspreis, nichts wird gekauft."""
    block = _fakten(state, "market_buy")
    if "house_prices" not in block:
        return None
    return _objekt(block["house_prices"])


def _billigstes_angebot(state: GameState, art_passt: Callable[[Any], bool]) -> Any | None:
    """Der EINE Preis-Kern beider Zweige (2.3.14, cosmergon#765): das billigste Angebot einer Art,
    die ``art_passt``, bezahlbar mit der ganzen Energie — und, wenn die Welt Hauspreise nennt,
    nur bis zum Hauspreis der Art. Vorher nahm der Baum das einzige Angebot einer Art von jedem
    Spieler bis zur ganzen Energie; ``reference_prices`` taugt nicht als Grenze, denn das
    billigste Fremdangebot ist genau das Angebot, das geprueft wird."""
    energy = _energy(state)
    hauspreise = _hauspreise(state)
    candidates = []
    for b in _market_buyable(state):
        art = getattr(b, "item_type", None)
        if not art_passt(art):
            continue
        price_f = _endlich(getattr(b, "price_energy", None))
        if price_f is None or price_f > energy:
            continue
        if hauspreise is not None:
            grenze = _endlich(hauspreise.get(art)) if isinstance(art, str) else None
            if grenze is None or grenze <= 0 or price_f > grenze:
                continue
        candidates.append((price_f, b))
    if not candidates:
        return None
    candidates.sort(key=lambda p: p[0])
    return candidates[0][1]


def _cheapest_buyable(state: GameState, persona: str) -> Any | None:
    allowed = PERSONA_BUYABLE_TYPES.get(persona, ("cube", "field"))
    return _billigstes_angebot(state, lambda art: allowed is None or art in allowed)


def _kauf_absichten(state: GameState) -> tuple[str, ...] | None:
    """v2.3.1 (S308) — Kaufabsicht statt Blindkauf (Server-P3b-Analog).

    ``None`` heisst: der Server nennt ``market_buy.preset_stock`` nicht
    (aelter als v1.65.4) — der Aufrufer faellt auf den Legacy-Typ-Filter
    zurueck (Durchlaessigkeits-Muster wie ``marauder_state``). Anlass:
    Socket-hand (diplomat) kaufte 203 Haus-Presets in 24 h, weil der Baum
    jeden Kauf mit dem billigsten erlaubten Listing begruendete — ein
    Vorrats-Gate war clientseitig strukturell unmoeglich (der State trug
    kein Inventar).
    """
    stock = _fakten(state, "market_buy").get("preset_stock")
    if stock is None:
        return None
    # 2.3.10: ein Vorrat, der keine Zahl ist, ist keiner, den der Baum lesen kann; er kauft
    # dann nichts (nicht der Blindkauf des Legacy-Zweigs).
    vorrat = _endlich(stock)
    if vorrat is None:
        return ()
    wuensche: list[str] = []
    # Saat-Nachschub: eigenes Feld vorhanden und Vorrat < 3 (Server-P3b-Grenze,
    # utility_selector._preset_absicht — dieselbe Zahl, dieselbe Bedeutung).
    if _fields(state) and vorrat < 3:
        wuensche.append("preset")
    # Bomben fuer die Feldlos-Kette: Ziele sichtbar und Arsenal < 3 (dieselbe
    # Schwelle wie _feldlos_eroberungs_zug: capture ab 3) — der Kauf ist der
    # Beschleuniger des Sammelns, nicht sein Ersatz.
    bomben = _zahl(_fakten(state, "start_mission").get("mega_bombs"))
    if not _fields(state) and _ziele(state) and bomben < 3:
        wuensche.append("mega_bomb")
    return tuple(wuensche)


def _gewolltes_buyable(state: GameState, persona: str) -> Any | None:
    """Der EINE Kauf-Kern fuer alle drei Eingaenge (is_valid, Resolver,
    Delta) — ein Gate an einem von zwei Eingaengen ist keines.

    v2.3.1: die Absicht ERSETZT den statischen PERSONA_BUYABLE_TYPES-Filter,
    dessen Anti-Hoarding-Ziel sie schaerfer erfuellt (kaufe nur, was du JETZT
    brauchst); der Filter wirkt nur noch im Legacy-Zweig fuer aeltere Server.
    """
    absichten = _kauf_absichten(state)
    if absichten is None:
        return _cheapest_buyable(state, persona)
    if not absichten:
        return None
    return _billigstes_angebot(state, lambda art: art in absichten)


def resolve_action_params(state: GameState, action: str, persona: str) -> dict[str, Any]:
    """Best-effort Parameter-Auswahl für die gewählte Action."""
    if action == "create_field":
        cubes = _universe_cubes(state)
        return {"cube_id": str(cubes[0].id)} if cubes else {}

    if action == "place_cells":
        # Bevorzuge empty_field, sonst fewest_cells
        target = _empty_field(state) or _fewest_cells_field(state)
        if target is None:
            return {}
        return {"field_id": str(target.id), "preset": _persona_preferred_preset(state)}

    if action == "evolve":
        f = _cheapest_evolvable_field(state)
        return {"field_id": str(f.id)} if f else {}

    if action == "upgrade_field":
        ausbau = _billigstes_ausbau(state)
        return dict(ausbau[0]) if ausbau else {}

    if action == "market_buy":
        b = _gewolltes_buyable(state, persona)
        return {"listing_id": str(b.listing_id)} if b else {}

    if action == "market_list":
        # v2.1.0: eine Quelle mit is_valid — Energie bei Überschuss, sonst
        # gedecktes Inventar-Item zum Markt-Referenzpreis.
        return _market_list_plan(state) or {}

    if action == "propose_contract":
        return _resolve_propose_contract(state, persona)

    # S206 Mission-System.
    if action == "start_mission":
        return _resolve_start_mission(state, persona)

    if action == "cancel_mission":
        return {}

    # v2.5.0 (cosmergon#624)
    if action == "heal_holes":
        plan = _heilplan(state)
        return {"field_id": plan[0]} if plan else {}
    if action == "buy_shield":
        return {}

    if action == "propose_from_template":
        return _resolve_propose_from_template(state, persona)

    return {}


def _resolve_propose_contract(state: GameState, persona: str) -> dict[str, Any]:
    """Vertragstyp UND Terms je Persona aus der Backend-Wahrheit.

    v2.1.1 (S298): Referenz sind models/contract.py:CONTRACT_TYPES + das
    Free-Tier-Gate agent_game.py:_FREE_CONTRACT_TYPES = {non_aggression,
    trade_agreement}. Vorher erfand der Baum "research_agreement" (existiert
    im Backend nicht -> validate_terms "Unknown contract type" -> HTTP 400,
    bei Comet-hand 156x in 22 h), und trade_agreement lief ohne den
    Pflicht-Term fee_discount_pct (required laut Schema) in dieselbe 400.
    """
    targets = _contract_targets(state)
    if not targets:
        return {}
    contract_plan = {
        "scientist": ("non_aggression", {"duration": 1000}),
        "trader": ("trade_agreement", {"fee_discount_pct": 10, "duration": 1000}),
        "warrior": ("non_aggression", {"duration": 1000}),
        "diplomat": ("non_aggression", {"duration": 1000}),
        "farmer": ("trade_agreement", {"fee_discount_pct": 10, "duration": 1000}),
        "expansionist": ("non_aggression", {"duration": 1000}),
    }
    contract_type, terms = contract_plan.get(persona, ("non_aggression", {"duration": 1000}))
    target = _annehmendes_ziel(targets, contract_type)
    if target is None:  # alle lehnen ab: kein Vorschlag, der nur Ruf kostet
        return {}
    return {
        "to_player_id": str(target.player_id),
        "contract_type": contract_type,
        # Backend-Validator (contract_manager.validate_terms) erwartet
        # API-Term-Key 'duration' (nicht 'duration_ticks' — das ist nur die
        # ORM-Column, models/contract.py:94). Verifiziert 2026-05-09 nach
        # Socket-hand 0/99 success-Empirie auf RPi 4 (S178).
        "terms": terms,
        "escrow_amount": 0,
    }


def _feldlos_eroberungs_zug(state: GameState) -> dict[str, Any] | None:
    """Der situative Zug des Feldlosen — loot -> mega_bombs -> capture.

    None heisst: der Server nennt keine Landweg-Fakten (aelter als v1.64.143)
    — der Aufrufer faellt auf den S306-Scout-Weg zurueck. Schwelle 3 Bomben:
    eine reisst ~12 Loecher (verwundbar ab >5), zwei Reserven gegen Heilung.

    v2.6.0 (cosmergon#1238): ``capture_field`` statt ``siege_field``. Die Eroberung
    oeffnet und sprengt selbst; eine Belagerung oeffnet nur, und seit cosmergon#806
    startet der Server danach keine Eroberung mehr. Ohne genug Bomben geht es zum
    gemeinsamen Angriff, wenn einer laeuft (cosmergon#1237): Dort wird geschossen,
    und beim Fall des Felds bekommt jeder Anwesende denselben Anteil.
    """
    sm_fakten = _fakten(state, "start_mission")
    bomben = _zahl(sm_fakten.get("mega_bombs"))
    ziele = _ziele(state)
    loot = _objekt(sm_fakten.get("richest_loot_field"))
    gemeinsam = _objekt(_fakten(state, "claim_field").get("joint_attack")).get("field_id")
    ziel = ziele[0]["field_id"] if bomben >= 3 and ziele else gemeinsam
    if ziel:
        return _mission_payload(
            "capture_field",
            {"target_field_id": str(ziel), "deadline_ticks": 2000, "lump_sum_reward": 100.0},
        )
    if loot.get("field_id"):
        return _mission_payload(
            "gather_spores",
            {"field_id": str(loot["field_id"]), "max_items": 10, "duration_ticks": 200},
        )
    return None


def _mission_payload(mission_type: str, mission_params: dict[str, Any]) -> dict[str, Any]:
    """v2.2.2 — der Draht-Vertrag von start_mission, an EINER Stelle.

    ActionRequest kennt mission_type/reward_energy NICHT als Top-Level-Felder;
    Pydantic verwirft Unbekanntes STILL, der Handler liest alles aus
    ``data.params`` — flach gebaute Payloads liefen deshalb IMMER in 422
    "mission_type required" (auch der S306-scout-Fix hat so nie gefeuert;
    die Tests pruefen seitdem die Draht-Form, nicht die Client-Form).
    Gleiche Fehlerklasse wie v2.1.2 bei propose_from_template.
    """
    return {
        "params": {
            "mission_type": mission_type,
            "params": mission_params,
            "reward_energy": 0,
        }
    }


def _resolve_start_mission(state: GameState, persona: str) -> dict[str, Any]:
    """Persona-Affinity-Default — konzept-mission-system §3 + persona-Reform.

    v2.1.0 (S297): reward_energy IMMER 0 — das Backend lehnt jede selbst
    erstellte Mission mit reward > 0 ab (S278-Selbstbelohnungs-Tor: „you
    would be paying yourself out of nothing"). Die 1000 aus v2.0.x waren ein
    garantierter 400. Und: params muessen FUELLBAR sein — das Schema verlangt
    echte UUIDs, ein None-field_id/cube_id ist ein garantierter 422. Lieber
    gar kein Kandidat als ein toter.
    """
    mission_by_persona = {
        "warrior": "gather_spores",  # Arsenal-Aufbau
        "expansionist": "gather_spores",  # Werkzeuge für Cube-Expansion
        "farmer": "gather_spores",  # Erntung
        # 2.3.7 (cosmergon#494): scientist erkundet nicht mehr. Die Erkundung lief mit
        # `wealth_estimate` ohne Zielspieler — 465 von 465 Auskuenften leer, und api-Agenten
        # sehen ihre Auskuenfte ohnehin nicht im Zustand. Der feldlose Notweg unten bleibt.
        "scientist": "gather_spores",
        "trader": "deliver_resource",  # Transport-Geschäft
        "diplomat": "patrol_field",  # Diplomatischer Rundgang
    }
    mission_type = mission_by_persona.get(persona, "gather_spores")

    # v2.2.0 (S307) — Eroberungs-Kette fuer Feldlose, VOR dem S306-Notfallweg:
    # der Server nennt seit v1.64.143 Bomben-Bestand, reichstes Loot-Feld und
    # Ziel-IDs direkt im State (`available_actions.start_mission/.claim_field`).
    # Damit ist der Weg zurueck zu Besitz vollstaendig clientseitig planbar:
    # Loot sammeln (gather braucht KEIN eigenes Feld — nur Existenz des Ziels)
    # -> mega_bombs -> capture_field, eine Mission fuer alles (v2.6.0).
    # Schwelle 3 Bomben: eine reisst ~12 Loecher (verwundbar ab >5), zwei
    # Reserven gegen Heilung — Socket-still gelang die Kette mit 13, das
    # Minimum soll nicht Perfektion verlangen.
    if not _fields(state):
        zug = _feldlos_eroberungs_zug(state)
        if zug is not None:
            return zug

    # v2.5.0 (cosmergon#624): Besitz in Gefahr geht vor jeder Persona-Mission. Wird ein bereites
    # Feld geclaimt, steht der Koerper als Wache darauf (``defend_field``); das Ende des Claims
    # bricht ihn nur, wenn der Verteidiger davor dort steht. Ohne Claim keine Wache.
    wache = _wache_zug(state)
    if wache is not None:
        return wache

    # S306 — Notfallweg vor Persona: wer KEIN Feld hat, klaert auf, egal welche
    # Persona er traegt. Alle anderen Missionsarten setzen eigenen Besitz
    # voraus (`gather_spores`/`patrol_field` brauchen ein Feld, das es nicht
    # gibt) und liefern `{}` — der Agent bliebe ohne jede Mission.
    # Aufklaerung ist dann kein Stil, sondern der einzige Weg zurueck: das
    # Terminal nennt verwundbare Ziele (`field_lookup`), und daraus wird eine
    # Eroberung. Besitz ist Existenzgrundlage, keine Geschmacksfrage.
    # (Greift seit v2.2.0 nur noch, wenn der Server die Landweg-Fakten NICHT
    # liefert — aeltere Server als v1.64.143.)
    if not _fields(state) and _reachable_cubes(state):
        mission_type = "scout_terminal"

    if mission_type == "scout_terminal":
        # S306: erreichbare Cubes, nicht Bauplaetze. Vorher stand hier
        # `_universe_cubes` — in einer vollen Welt immer leer, wodurch die
        # Terminal-Mission auf `gather_spores` zurueckfiel und ein feldloser
        # Agent dort endgueltig strandete.
        cubes = _reachable_cubes(state)
        if not cubes:
            mission_type = "gather_spores"  # Fallback auf den Feld-Weg
        else:
            return _mission_payload(
                "scout_terminal",
                {"cube_id": str(cubes[0].id), "query_type": "wealth_estimate"},
            )
    fields = _bereite_felder(state, _fields(state))
    if not fields:
        return {}
    return _mission_payload(
        "gather_spores",
        {"field_id": str(fields[0].id), "max_items": 10, "duration_ticks": 200},
    )


_WACHE_BEI_CLAIM = 2.0
"""v2.5.0 (cosmergon#624): Lage-Gewicht der Wache. Liegt ueber jeder moeglichen Kuer-Summe
(Basis 1,0 + groesster Persona-Bias 0,3 + Kompass 0,2 + Lern-Term 0,15 = 1,65) und ueber dem
Heilen ab Schwelle (``_HEILEN_AB_SCHWELLE``)."""
_HEILEN_AB_SCHWELLE = 1.8
_HEILEN_UNTER_SCHWELLE = 0.65
_SCHILD_GEWICHT = 0.55
_BEDROHT_ANTEIL = 0.6
"""Ab diesem Anteil der Verwundbarkeits-Schwelle (``holes_threshold``) gilt ein Feld als bedroht."""
_HEILEN_MAX_ANTEIL_ENERGIE = 0.5
_SCHILD_MAX_ANTEIL_ENERGIE = 0.2


def _wache_zug(state: GameState) -> dict[str, Any] | None:
    """v2.5.0 (cosmergon#624): ``defend_field`` auf dem bereiten Feld, dessen Claim zuerst endet.

    Parameter alle drei Pflicht: ``field_id``, ``duration_ticks`` (Rest des Claims, 50...1000;
    fehlt Ende oder Tick: 200), ``rate_per_tick`` 1,0. ``None`` ohne Claim auf einem bereiten
    Feld; ein SDK-Feld ohne ``under_claim`` zaehlt als ohne Claim."""
    geclaimt = [
        f
        for f in _bereite_felder(state, _fields(state))
        if getattr(f, "under_claim", False) is True
    ]
    if not geclaimt:
        return None

    def ende(f: Any) -> float:
        wert = _endlich(getattr(f, "claim_ends_tick", None))
        return math.inf if wert is None else wert

    feld = min(geclaimt, key=ende)  # min ist stabil: bei Gleichstand das erste
    jetzt = _endlich(getattr(state, "tick", None))
    schluss = _endlich(getattr(feld, "claim_ends_tick", None))
    if jetzt is None or schluss is None:
        dauer = 200
    else:
        dauer = int(min(1000, max(50, schluss - jetzt)))
    return _mission_payload(
        "defend_field",
        {"field_id": str(feld.id), "duration_ticks": dauer, "rate_per_tick": 1.0},
    )


def _loch_schwelle(state: GameState) -> float | None:
    """Ab wie vielen Loechern ein Feld verwundbar ist (``start_mission.holes_threshold``)."""
    schwelle = _endlich(_fakten(state, "start_mission").get("holes_threshold"))
    return schwelle if schwelle is not None and schwelle > 0 else None


def _heilplan(state: GameState) -> tuple[str, float, float] | None:
    """v2.5.0 (cosmergon#624): (field_id, Loecher, Schwelle) des zu heilenden Felds, sonst ``None``.

    Der Server nennt in ``available_actions.heal_holes.fields`` je Feld Loecher und Preis. Gewaehlt
    wird das Feld mit den meisten Loechern, das mindestens 60 % der Schwelle hat und dessen Preis
    hoechstens die Haelfte der freien Energie kostet. Ohne Schwelle oder Fakten: ``None``."""
    schwelle = _loch_schwelle(state)
    if schwelle is None:
        return None
    energie = _energy(state)
    bester: tuple[str, float, float] | None = None
    for eintrag in _liste(_fakten(state, "heal_holes").get("fields")):
        if not isinstance(eintrag, dict):
            continue
        kennung = eintrag.get("field_id")
        loecher = _endlich(eintrag.get("holes"))
        kosten = _endlich(eintrag.get("cost"))
        if not isinstance(kennung, str) or not kennung or loecher is None or kosten is None:
            continue
        if loecher < _BEDROHT_ANTEIL * schwelle or kosten < 0:
            continue
        if kosten > _HEILEN_MAX_ANTEIL_ENERGIE * energie:
            continue
        if bester is None or loecher > bester[1]:
            bester = (kennung, loecher, schwelle)
    return bester


def _turnier_cubes(state: GameState) -> set[str]:
    """Cubes, in denen ein Turnierkoerper des Agenten steht (``state.marauders``, ``kind`` =
    ``tournament``). ``tournament.bodies`` nennt weder Art noch Cube."""
    cubes: set[str] = set()
    roh = getattr(state, "marauders", None)
    for koerper in roh if isinstance(roh, list | tuple) else ():
        if (
            isinstance(koerper, dict)
            and koerper.get("kind") == "tournament"
            and isinstance(koerper.get("cube_id"), str)
            and koerper["cube_id"]
        ):
            cubes.add(koerper["cube_id"])
    return cubes


def _hauptwelt_bedroht(state: GameState) -> bool:
    """v2.5.0 (cosmergon#624): ein eigenes Feld ausserhalb des Turnier-Cubes ist geclaimt oder zu 60 %
    der Schwelle durchloechert. Der Server liefert kein ``threatened``; der Baum leitet es ab."""
    turnier = _turnier_cubes(state)
    schwelle = _loch_schwelle(state)
    for f in _fields(state):
        if str(getattr(f, "cube_id", None)) in turnier:
            continue
        if getattr(f, "under_claim", False) is True:
            return True
        loecher = _endlich(getattr(f, "hole_count", None))
        if schwelle is not None and loecher is not None and loecher >= _BEDROHT_ANTEIL * schwelle:
            return True
    return False


def _schild_kaufbar(state: GameState) -> bool:
    """v2.5.0 (cosmergon#624): Schild nur bei bedrohter Hauptwelt, ohne aktives Schild, bis 20 % der Energie."""
    fakten = _fakten(state, "buy_shield")
    kosten = _endlich(fakten.get("cost"))
    if kosten is None or kosten <= 0:
        return False
    if fakten.get("active"):
        return False
    if kosten > _SCHILD_MAX_ANTEIL_ENERGIE * _energy(state):
        return False
    return _hauptwelt_bedroht(state)


def _lage_gewicht(state: GameState, action: str, params: dict[str, Any]) -> float:
    """v2.5.0 (cosmergon#624): additives Gewicht der Lage „Besitz in Gefahr“, sonst 0,0.

    Wache bei Claim 2,0 (``_WACHE_BEI_CLAIM``) · Heilen 0,65 unter, 1,8 ab der Schwelle ·
    Schild 0,55. Ohne Lage ist es 0,0, die Summe bleibt wie vor 2.5.0."""
    if action == "start_mission":
        if _objekt(params.get("params")).get("mission_type") == "defend_field":
            return _WACHE_BEI_CLAIM
        return 0.0
    if action == "heal_holes":
        plan = _heilplan(state)
        if plan is None:
            return 0.0
        return _HEILEN_AB_SCHWELLE if plan[1] >= plan[2] else _HEILEN_UNTER_SCHWELLE
    if action == "buy_shield":
        return _SCHILD_GEWICHT
    return 0.0


def _bereite_felder(state: GameState, fields: list[Any]) -> list[Any]:
    """v2.3.9 (cosmergon#529): nur Felder, auf denen der Server einen Start jetzt annimmt.

    ``available`` gilt dem Hauptkoerper; ein Arena-Feld gehoert dem Turnierkoerper, und der
    ist im Turnier oft beschaeftigt (Root-storm: 38/38 „on_mission“ im Turnier). Der Server
    nennt die startbaren Felder in ``start_mission.ready_fields``. Fehlt die Liste (aelterer
    Server), bleibt die Feldliste, wie sie ist.

    2.3.10 (cosmergon#492): die Menge entsteht einmal, nur aus Zeichenketten. Bis 2.3.9 wurde sie
    fuer jedes Feld neu gebildet (Felder x startbare Felder je Zug), und eine Liste darin, die
    sich nicht in eine Menge legen laesst, beendete den Aufrufer.
    """
    bereit = _fakten(state, "start_mission").get("ready_fields")
    if bereit is None:
        return fields
    startbar = {b for b in _liste(bereit) if isinstance(b, str)}
    return [f for f in fields if str(f.id) in startbar]


def _resolve_propose_from_template(state: GameState, persona: str) -> dict[str, Any]:
    """Persona-spezifische Template-Wahl (S204 konzept-vertrags-vorlagen).

    v2.1.2 (S298): zwei Korrekturen am Live-Fall Comet-hand.
    (1) template_id/mode/slots MUESSEN im ``params``-Sub-Dict reisen:
    das SDK legt act()-kwargs flach in den Body, ActionRequest kennt diese
    Felder aber nicht (Pydantic verwirft sie) — der Handler las None und
    antwortete 422 "params.template_id required", bei jedem Versuch.
    (2) Nur Free-Tier-konforme Templates (T07/T08): T09_ALLIANCE/T06_TRIBUTE
    rendern zu alliance/tribute, die das Free-Tier-Gate beim direkten
    propose_contract mit 402 ablehnt — der Template-Weg soll dieselbe Regel
    leben, nicht sie umgehen.
    """
    targets = _contract_targets(state)
    if not targets:
        return {}
    t08 = ("T08_NON_AGGRESSION", {})
    t07 = ("T07_TRADE_AGREEMENT", {"fee_discount_pct": 10})
    template_by_persona = {
        "warrior": t08,
        "diplomat": t08,
        "trader": t07,
        "farmer": t07,
        "scientist": t08,
        "expansionist": t08,
    }
    template_id, extra_slots = template_by_persona.get(persona, t08)
    art = "trade_agreement" if template_id == t07[0] else "non_aggression"
    ziel = _annehmendes_ziel(targets, art)
    if ziel is None:
        return {}
    return {
        "params": {
            "template_id": template_id,
            "mode": "targeted",
            "slots": {
                "partner_id": str(ziel.player_id),
                "duration": 1000,
                **extra_slots,
            },
        },
        "escrow_amount": 0,
    }


# --- Predict-Delta-Funktionen (was ändert die Action am State?) --------------


def _delta_create_field(state: GameState, n_fields: int) -> dict[str, float]:
    """Delta eines Feld-Kaufs: Kosten, +1 Feld, Verwässerung der avg_cells."""
    next_cost = _next_field_cost(state)
    return {
        "energy": -next_cost,
        "field_count": +1,
        "avg_cells": -(
            (
                sum(getattr(f, "active_cell_count", 0) or 0 for f in _fields(state))
                / max(n_fields, 1)
            )
            - (
                sum(getattr(f, "active_cell_count", 0) or 0 for f in _fields(state))
                / max(n_fields + 1, 1)
            )
        ),
    }


def _delta_place_cells(params: dict[str, Any], n_fields: int) -> dict[str, float]:
    """Delta einer Saat: Preset-Kosten + geschätzte Zell-Zunahme."""
    preset = params.get("preset", "block")
    cost = _PRESET_COST.get(preset, 5)
    # blinker fügt ~3 cells, glider ~5, etc. Schätzung:
    cells_added = {"block": 4, "blinker": 3, "toad": 6, "glider": 5, "r_pentomino": 5}.get(
        preset, 4
    )
    avg_cells_delta = cells_added / max(n_fields, 1) if n_fields else 0
    return {
        "energy": -cost,
        "avg_cells": +avg_cells_delta,
        "patterns_established": +1 if preset != "block" else 0,
    }


def _delta_market_buy(state: GameState) -> dict[str, float]:
    """Delta des Kaufs mit Absicht (v2.3.1 — derselbe Kern wie is_valid/Resolver)."""
    b = _gewolltes_buyable(state, (getattr(state, "persona_type", None) or "scientist").lower())
    if b is None:
        return {}
    price = getattr(b, "price_energy", 0) or 0
    item_type = getattr(b, "item_type", None)
    return {
        "energy": -float(price),
        "inventory_growth": +1,
        "is_cube_or_field": 1.0 if item_type in ("cube", "field") else 0.0,
    }


def _delta_start_mission(params: dict[str, Any]) -> dict[str, float]:
    """Mission blockt den Marauder für duration_ticks, kostet upfront
    reward_energy als Reserve. Goal-Effekt je mission_type."""
    mission_type = params.get("mission_type", "")
    reward = float(params.get("reward_energy", 0) or 0)
    delta: dict[str, float] = {"energy": -reward, "active_missions": +1}
    if mission_type == "gather_spores":
        delta["inventory_growth"] = float(params.get("params", {}).get("max_items") or 10)
    elif mission_type == "capture_field":
        delta["field_count"] = +1
    elif mission_type == "heal_holes_field":
        delta["field_health"] = +1
    return delta


def _delta_evolve(state: GameState) -> dict[str, float]:
    """Tier-Aufstieg eines Fields: Kosten raus, ein entwickeltes Feld mehr."""
    f = _cheapest_evolvable_field(state)
    if f is None:
        return {}
    tier = getattr(f, "entity_tier", 1) or 1
    cost = EVOLUTION_COST_BY_TIER.get(tier, 1_000)
    return {"energy": -cost, "evolved_fields": +1}


def _delta_upgrade_field(state: GameState) -> dict[str, float]:
    """2.4.1: investment in an own field, like evolve.

    Cost out; no goal metric reads ``field_investment``, so the persona bias decides, as for
    evolve outside the evolve goal."""
    ausbau = _billigstes_ausbau(state)
    if ausbau is None:
        return {}
    return {"energy": -ausbau[1], "field_investment": +1}


def _predict_delta(state: GameState, action: str, params: dict[str, Any]) -> dict[str, float]:
    """Schätzt State-Delta für die Action. Wird vom Score genutzt um
    Goal-Distance-Reduktion zu messen."""
    n_fields = len(_fields(state))

    if action == "wait":
        return {}

    if action == "create_field":
        return _delta_create_field(state, n_fields)

    if action == "place_cells":
        return _delta_place_cells(params, n_fields)

    if action == "evolve":
        return _delta_evolve(state)

    if action == "upgrade_field":
        return _delta_upgrade_field(state)

    if action == "market_buy":
        return _delta_market_buy(state)

    if action == "market_list":
        # Annahme: list-fee marginal, Verkauf ist ungewiss aber positiv
        list_price = params.get("price_energy", 450)
        return {"energy_listed": +float(list_price), "energy": -10.0}  # listing-fee

    if action == "propose_contract":
        return {"energy": -float(params.get("escrow_amount", 0) or 0), "active_contracts": +1}

    # S206 Marauder-Mission-System Phase 2.
    if action == "start_mission":
        return _delta_start_mission(params)

    if action == "cancel_mission":
        return {"active_missions": -1}

    # S206 Item-Pickups + Inventar-Bewegungen.
    if action in ("collect_spore", "pickup_drop", "shoot_spore"):
        return {"inventory_growth": +1}
    if action == "transfer_inventory":
        return {"inventory_growth": -float(params.get("count", 1) or 1)}
    if action == "place_deployable":
        return {"inventory_growth": -1}

    # S206 Capture/Heal/Terminal-Actions.
    if action == "claim_field":
        return {"field_count": +1}
    if action == "heal_holes":
        return {"field_health": +1, "energy": -100.0}
    if action == "terminal_query":
        return {"intel_growth": +1, "energy": -50.0}
    if action == "propose_from_template":
        # template-spezifischer escrow im params['escrow_amount']
        return {
            "energy": -float(params.get("escrow_amount", 0) or 0),
            "active_contracts": +1,
        }

    return {}


# --- Score-Funktion (generisch, mit Goal-Metric) -----------------------------


def _feldloser_missions_zug(
    state: GameState, action: str, params: dict[str, Any], goal_metric: dict[str, Any]
) -> bool:
    """v2.2.1 (S307): Feldlos ist die Eroberungs-Kette neben create_field die
    einzige NACHHALTIGE Income-Quelle — market_list ist ein Einmal-Boost.
    Eigenes Praedikat, weil _predict_delta Missionen nicht modelliert (der
    Sonderfall muss VOR dem delta-Guard greifen).

    v2.3.0 (S308): die Bedingung ``kind == "energy_at_least"`` ist RAUS. Sie
    koppelte den Sonderfall an die Subsistenz-Lage — gebaut am Fall Socket-hand
    (Diplomat, Schwelle 20k, permanent Subsistenz). Ein SOLVENTER Feldloser
    (Comet-hand: scientist, Schwelle 2.000, Guthaben 11.449, decay-frei unterm
    Floor) erreicht Subsistenz nie, sein Ziel ist ``field_count_at_least`` —
    der Sonderfall griff nicht, start_mission bekam 0.0 und verlor die
    Abstimmung 0.20:0.15 gegen market_list. Ergebnis: minütliches Listing statt
    Rueckkehr ins Spiel. Die S306-Founder-Direktive ist feldlos-basiert („wer
    KEIN Feld hat, klaert auf, egal welche Persona — Besitz ist
    Existenzgrundlage"), nicht subsistenz-basiert.

    Die Founder-Ordnung „freier Slot schlaegt Erobern" (S307: 0.9 <
    create_field) steht dafuer jetzt STRUKTURELL hier: ist ``create_field``
    gueltig (Slot frei + bezahlbar), schweigt der Sonderfall — der
    create_field-Pfad gewinnt dann ohne Wettrennen der Persona-Biases. Als
    Score-Duell waere die Ordnung persona-abhaengig gekippt (scientist:
    create_field-Bias −0.2 gegen start_mission +0.15 haette Erobern ueber den
    freien Slot gestellt).
    """
    return (
        action == "start_mission"
        and bool(params)
        and len(_fields(state)) == 0
        and not is_valid(state, "create_field")
    )


def score_action(
    state: GameState, action: str, params: dict[str, Any], goal_metric: dict[str, Any]
) -> float:
    """Wie sehr reduziert die Action die Distanz zum Goal? [0, 1], hoeher = besser.

    Duenner Flur: der Feldlos-Sonderfall greift VOR der delta-Logik
    (_predict_delta modelliert Missionen nicht); alles andere entscheidet
    ``_score_gegen_ziel``.
    """
    if action in ("heal_holes", "buy_shield"):
        return 0.0  # v2.5.0 (cosmergon#624): das Gewicht kommt nur aus ``_lage_gewicht``
    if _feldloser_missions_zug(state, action, params, goal_metric):
        return 0.9  # v2.2.1: < 1.0 (create_field) — freier Slot schlaegt Erobern
    return _score_gegen_ziel(state, action, params, goal_metric)


def _score_energie_ziel(
    state: GameState, action: str, delta: dict[str, Any], goal_metric: dict[str, Any]
) -> float:
    target = float(goal_metric.get("target", 0))
    gap = max(0.0, target - _energy(state))
    if gap == 0:
        return 0.1  # Goal erreicht, Action irrelevant aber kein negativ
    # Sonderfall: 0 Fields + create_field ist EINZIGE sustainable Income-Quelle.
    # Ohne Field gibt es kein Conway-Income, market_list ist einmaliger Boost,
    # danach wieder im selben State. Bootstrap braucht create_field absolut.
    if action == "create_field" and len(_fields(state)) == 0:
        return 1.0
    # Direktes Energy-Plus; 0.5 weil market_list ungewisser Verkauf
    e_delta = delta.get("energy", 0.0) + delta.get("energy_listed", 0.0) * 0.5
    return max(0.0, min(1.0, e_delta / gap))


def _score_zellen_ziel(
    state: GameState, action: str, delta: dict[str, Any], goal_metric: dict[str, Any]
) -> float:
    target = float(goal_metric.get("target", 100))
    fields = _fields(state)
    if not fields:
        return 0.5 if action == "create_field" else 0.0
    current = sum(getattr(f, "active_cell_count", 0) or 0 for f in fields) / len(fields)
    gap = max(0.0, target - current)
    if gap == 0:
        return 0.1
    # Direction-based scoring: jede Action die in richtige Richtung wirkt
    # bekommt einen Mindest-Score, auch bei geringer Magnitude. Sonst
    # wird bei vielen Fields der Cell-Anstieg pro place_cells (1/N) zu klein
    # bewertet und Pet würde nie Cells nachfüllen (S171 Pulsar-eye-Befund).
    avg_cells_delta = delta.get("avg_cells", 0.0)
    if avg_cells_delta > 0:
        # Right-direction action — base score 0.7, plus magnitude-Bonus.
        return 0.7 + min(0.3, avg_cells_delta / gap)
    return 0.0  # Wrong direction oder kein Effekt


def _score_bestands_ziele(
    state: GameState, action: str, delta: dict[str, Any], kind: str, goal_metric: dict[str, Any]
) -> float:
    """Die kleinen Ziel-Arten: Felder, Evolves, Muster, Vertraege, Inventar, Markt."""
    if kind == "field_count_at_least":
        gap = max(0, int(goal_metric.get("target", 1)) - len(_fields(state)))
        if gap == 0:
            return 0.1
        return 0.8 if delta.get("field_count", 0) > 0 else 0.0
    if kind == "evolved_fields_at_least":
        return 1.0 if delta.get("evolved_fields", 0) > 0 else 0.0
    if kind == "patterns_established":
        return 0.8 if delta.get("patterns_established", 0) > 0 else 0.0
    if kind == "active_contracts_at_least":
        # cosmergon#711: wie field_count_at_least — ist das Ziel erreicht, kein Hoechstwert mehr
        # (Vortex-bright schlug bei 222 aktiven Vertraegen 430 weitere am Tag vor).
        aktiv = len(getattr(state, "active_contracts", ()) or ())
        if int(goal_metric.get("target", 1)) - aktiv <= 0:
            return 0.1
        return 1.0 if delta.get("active_contracts", 0) > 0 else 0.0
    if kind == "all_fields_min_cells":
        # place_cells auf das Field mit den wenigsten Cells reduziert die Distanz
        if action == "place_cells":
            fewest = _fewest_cells_field(state)
            if fewest:
                current = getattr(fewest, "active_cell_count", 0) or 0
                if current < float(goal_metric.get("target", 30)):
                    return 0.9
        return 0.0
    if kind == "fields_use_inventory":
        return 0.8 if action in ("create_field", "place_cells") else 0.0
    if kind == "energy_growth_via_market":
        return 0.8 if action in ("market_buy", "market_list") else 0.0
    return 0.0


def _score_gegen_ziel(
    state: GameState, action: str, params: dict[str, Any], goal_metric: dict[str, Any]
) -> float:
    """Dispatcher der Ziel-Metriken — Logik unveraendert seit v2.0.2, nur
    entlang der kind-Naehte zerlegt (§11.2)."""
    delta = _predict_delta(state, action, params)
    if not delta:
        return 0.0
    kind = goal_metric.get("kind", "")
    if kind == "energy_at_least":
        return _score_energie_ziel(state, action, delta, goal_metric)
    if kind == "avg_cells_at_least":
        return _score_zellen_ziel(state, action, delta, goal_metric)
    return _score_bestands_ziele(state, action, delta, kind, goal_metric)


# --- Decision-Pipeline -------------------------------------------------------


def _kennung(wert: Any) -> uuid.UUID | None:
    """Eine Kennung, wie der Server sie liest (jede Schreibweise von ``uuid.UUID``), sonst ``None``."""
    try:
        return uuid.UUID(str(wert))
    except ValueError:
        return None


def _kostet_mich(state: GameState, ctype: str, terms: Any) -> bool:
    """2.3.11 (cosmergon#560): ein Angebot, das diesen Agenten zahlen laesst.

    Ein Tribut, bei dem er zahlt oder der Zahler nicht zu lesen ist, und ein Buendnis mit
    Kosten je Tick (auch unlesbaren). Dieselbe Regel wie Shikigon ``brain/contracts.py:_kind_costs``.
    Die uebrigen Arten, die der Baum annimmt, bucht die Welt ohne Escrow nicht.
    """
    terms = _objekt(terms)
    if ctype == "alliance":
        wert = terms.get("cost_per_tick")
        return wert is not None and _endlich(wert) != 0.0
    if ctype == "tribute":
        ich = _kennung(getattr(state, "agent_id", None))
        zahler = _kennung(terms.get("payer_id"))
        return ich is None or zahler is None or zahler == ich
    return False


def _decide_pending_contract(state: GameState, persona: str) -> tuple[str, dict[str, Any]] | None:
    """S204 — wenn pending contract addressed an mich, entscheide accept/reject.

    Schaut auf state.pending_contracts (vom SDK in state-poll geliefert).
    Returnt None wenn keine Entscheidung anliegt (Tree-Decider macht normalen Pfad).
    """
    pending = getattr(state, "pending_contracts", None) or []
    if not pending:
        return None
    bias = PERSONA_CONTRACT_BIAS.get(persona, {})
    for c in pending:
        ctype = c.get("contract_type") if isinstance(c, dict) else getattr(c, "contract_type", None)
        cid = c.get("contract_id") if isinstance(c, dict) else getattr(c, "contract_id", None)
        # 2.3.10 (cosmergon#492): Art und Kennung als Zeichenkette; eine Liste als Art liess
        # ``bias.get`` werfen (nicht hashbar).
        if not isinstance(ctype, str) or not ctype or not isinstance(cid, str) or not cid:
            continue
        # v2.3.9 (cosmergon#529): der Server sagt vorher, dass die Annahme scheitert (S253).
        if isinstance(c, dict) and c.get("acceptable") is False:
            return ("reject_contract", {"contract_id": str(cid)})
        decision = bias.get(ctype)
        terms = c.get("terms") if isinstance(c, dict) else getattr(c, "terms", None)
        if decision == "accept" and _kostet_mich(state, ctype, terms):
            return ("reject_contract", {"contract_id": str(cid)})
        if decision == "accept":
            return ("accept_contract", {"contract_id": str(cid), "escrow_amount": 0.0})
        if decision == "reject":
            return ("reject_contract", {"contract_id": str(cid)})
    return None


def _score_pool(
    state: GameState,
    persona: str,
    action_pool: tuple[str, ...],
    goal_metric: dict[str, Any],
    bias_map: dict[str, float],
    compass_modifier: dict[str, float],
    blocked: frozenset[str],
) -> dict[str, tuple[float, dict[str, Any]]]:
    """Validity + Score über den Aktions-Pool (Basis + Persona- + Compass-Bias)."""
    scores: dict[str, tuple[float, dict[str, Any]]] = {}
    # v2.5.0 (cosmergon#624): der Pflicht-Pool wird in jeder Lage mitbewertet, ohne Dopplung.
    pool = action_pool + tuple(a for a in PFLICHT_POOL if a not in action_pool)
    for action in pool:
        if action not in VALID_ACTIONS:
            continue
        if action in blocked:
            continue  # v2.1.0 Backoff — der Loop hat sie gesperrt
        if not is_valid(state, action):
            continue
        params = resolve_action_params(state, action, persona)
        base = score_action(state, action, params, goal_metric)
        persona_b = bias_map.get(action, 0.0)
        compass_b = compass_modifier.get(action, 0.0)
        final = base + persona_b + compass_b + _lage_gewicht(state, action, params)
        scores[action] = (final, params)
    return scores


def _addiert(a: dict[str, float], b: dict[str, float]) -> dict[str, float]:
    """Zwei additive Modifikatoren zu einem; ohne ``b`` ist es ``a`` selbst (bit-identisch)."""
    if not b:
        return a
    return {k: a.get(k, 0.0) + b.get(k, 0.0) for k in set(a) | set(b)}


class TreeDecider:
    """GOBT-Pattern decider: Subsistenz-Check + Persona-Charakter-Cycle.

    v2.1.0 (S297): ``decide`` nimmt optional ``blocked`` — Aktionen, die der
    aufrufende Loop nach wiederholten identischen Fehlschlägen vorübergehend
    gesperrt hat (Backoff lebt im Loop, der Decider bleibt zustandslos).
    """

    name: str = "tree"
    version: str = "2.6.0"

    def __init__(self, store: Any | None = None) -> None:
        """``store``: where the agent keeps its experience (cosmergon#749).

        Any ``cosmergon_agent.experience.ExperienceStore`` — the default is
        ``FileExperienceStore``. ``None`` (the default): the tree decides exactly as before.
        """
        self.store = store

    def _lern_bias(self, state: GameState) -> dict[str, float]:
        """4. Bias-Schicht (2.4.0): Vorsprung der Zugarten aus der eigenen Erfahrung, ±0,15.

        Leer ohne Speicher oder mit einem SDK ohne ``experience`` — dann bit-identisch.
        """
        if self.store is None:
            return {}
        try:
            from cosmergon_agent.experience import advantage_bias, situation
        except ImportError:
            return {}
        return advantage_bias(self.store.advantage(situation(state)))

    async def observe(
        self, state: GameState, action: str, params: dict[str, Any], result: Any
    ) -> None:
        """Was der Zug bewirkt hat, in den Speicher (``ObservingDecider``, cosmergon#749)."""
        if self.store is None:
            return
        try:
            from cosmergon_agent.experience import direct_effect, situation
        except ImportError:
            return
        record_move = getattr(self.store, "record_move", None)
        if callable(record_move):
            record_move(action, situation(state), result)
            return
        value = direct_effect(result)
        if value is not None:
            self.store.record(action, situation(state), value)

    async def decide(
        self, state: GameState, blocked: frozenset[str] = frozenset()
    ) -> tuple[str, dict[str, Any]]:
        # Critical-Energy → wait (Sink-Schutz, vor allen Layern)
        if _energy(state) < CRITICAL_ENERGY:
            return ("wait", {})

        persona = (getattr(state, "persona_type", None) or "scientist").lower()
        if persona not in PERSONA_ACTION_POOLS:
            persona = "scientist"  # default

        # S204 Layer 0 — Pending Contracts haben Vorrang (Founder-Direktive
        # "ALLE dürfen ALLES vereinbaren"). Pro decide()-Call max 1 Vertrags-
        # Entscheidung, dann normaler Tree-Pfad.
        contract_decision = _decide_pending_contract(state, persona)
        # 2.3.7 (cosmergon#491): auch ein Vertragszug haelt die Sperrliste ein — der Loop sperrt
        # einen Zug, den der Server wiederholt ablehnt; vorher kam er hier trotzdem zurueck.
        if contract_decision is not None and contract_decision[0] not in blocked:
            return contract_decision

        compass = getattr(state, "compass_preset", None)

        # Layer 1: Subsistenz-Check
        if needs_subsistence(state, persona):
            action_pool: tuple[str, ...] = SUBSISTENCE_POOL
            goal_metric = {
                "kind": "energy_at_least",
                "target": subsistence_threshold(persona, state) * 1.5,
            }
            bias_map = SUBSISTENCE_BIAS
        else:
            # Layer 2: Persona-Charakter
            action_pool = PERSONA_ACTION_POOLS[persona]
            goal_metric = persona_current_goal(state, persona)
            bias_map = PERSONA_ACTION_BIAS.get(persona, {})

        # Compass-Modifier (additiv) + 2.4.0 Lern-Term aus der eigenen Erfahrung (additiv)
        compass_modifier = _addiert(
            COMPASS_BIAS.get(compass or "autonomous", {}), self._lern_bias(state)
        )

        scores = _score_pool(
            state, persona, action_pool, goal_metric, bias_map, compass_modifier, blocked
        )

        if not scores:
            return ("wait", {})

        # Argmax
        best = max(scores.keys(), key=lambda a: scores[a][0])
        action, params = best, scores[best][1]

        if action not in VALID_ACTIONS:
            logger.warning("v2.0.0 produced invalid action %r → wait", action)
            return ("wait", {})

        return action, params

    async def healthcheck(self) -> bool:
        return True
