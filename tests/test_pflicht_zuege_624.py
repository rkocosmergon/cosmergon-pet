"""Pflicht-Zuege des Baums bei Besitz in Gefahr (2.5.0, cosmergon#624).

Wache bei Claim (``defend_field``), Loecher heilen (``heal_holes``), Schild kaufen
(``buy_shield``). Alle Faelle tabellengetrieben; Zustaende gebaut wie ``_make_state`` in
``test_tree_decider.py``. Gegenprobe: gegen 2.4.2 rot (es gibt weder Wache noch Heilen noch
Schild, ``buy_shield`` ist keine gueltige Aktion).
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest
from cosmergon_agent.state import Field

from cosmergon_pet import decider_tree as d
from cosmergon_pet.decider_tree import VALID_ACTIONS, TreeDecider
from cosmergon_pet.persona_profiles import (
    COMPASS_BIAS,
    PERSONA_ACTION_BIAS,
    PERSONA_ACTION_POOLS,
    PFLICHT_POOL,
    SUBSISTENCE_BIAS,
    SUBSISTENCE_POOL,
    needs_subsistence,
    persona_current_goal,
)

PERSONAS = ("scientist", "trader", "warrior", "diplomat", "farmer", "expansionist")
SCHWELLE = 10  # holes_threshold, wie der Server sie nennt
TICK = 1000


def _feld(
    kennung: str,
    *,
    cube: str = "c1",
    claim: bool = False,
    ende: int | None = None,
    loecher: int = 0,
) -> Field:
    return Field(
        id=kennung,
        cube_id=cube,
        z_position=0,
        active_cell_count=20,
        under_claim=claim,
        claim_ends_tick=ende,
        hole_count=loecher,
    )


def _zustand(
    *,
    persona: str = "scientist",
    energie: float = 50_000,
    felder: list[Any] | None = None,
    kompass: str | None = None,
    koerper: str | None = "recovery",
    bereit: list[str] | None = None,
    heilen: list[dict[str, Any]] | None = None,
    schild: dict[str, Any] | None = None,
    schwelle: Any = SCHWELLE,
    turnier: Any = None,
) -> Any:
    felder = felder if felder is not None else [_feld("f1")]
    start: dict[str, Any] = {"available": True}
    if koerper is not None:
        start["marauder_state"] = koerper
    if bereit is not None:
        start["ready_fields"] = bereit
    if schwelle is not None:
        start["holes_threshold"] = schwelle
    fakten: dict[str, Any] = {"start_mission": start}
    if heilen is not None:
        fakten["heal_holes"] = {"fields": heilen}
    if schild is not None:
        fakten["buy_shield"] = schild
    return SimpleNamespace(
        persona_type=persona,
        energy=energie,
        tick=TICK,
        fields=felder,
        universe_cubes=[],
        available_actions=fakten,
        world_briefing=SimpleNamespace(market=SimpleNamespace(buyable=[]), contract_targets=[]),
        compass_preset=kompass,
        tournament=None,
        marauders=turnier,
    )


def _wache(params: dict[str, Any]) -> dict[str, Any]:
    assert params["params"]["mission_type"] == "defend_field"
    return params["params"]["params"]


# --- B2 Wache bei Claim ------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize("kompass", [None, "autonomous", "defend", "attack", "grow", "trade"])
@pytest.mark.parametrize("persona", PERSONAS)
async def test_claim_koerper_frei_feld_bereit_gibt_die_wache(persona: str, kompass: str | None):
    state = _zustand(
        persona=persona,
        kompass=kompass,
        felder=[_feld("f1"), _feld("f2", claim=True, ende=TICK + 300)],
        bereit=["f1", "f2"],
    )
    action, params = await TreeDecider().decide(state)
    assert action == "start_mission"
    wache = _wache(params)
    assert wache["field_id"] == "f2"
    assert wache["duration_ticks"] == 300
    assert wache["rate_per_tick"] == 1.0


@pytest.mark.asyncio
@pytest.mark.parametrize("persona", PERSONAS)
@pytest.mark.parametrize("koerper", ["on_mission", "dead", "returning"])
async def test_claim_koerper_unterwegs_gibt_keinen_start(persona: str, koerper: str):
    state = _zustand(
        persona=persona,
        koerper=koerper,
        felder=[_feld("f1", claim=True, ende=TICK + 300)],
        bereit=["f1"],
    )
    action, _ = await TreeDecider().decide(state)
    assert action != "start_mission"


@pytest.mark.asyncio
@pytest.mark.parametrize("persona", PERSONAS)
async def test_claim_auf_nicht_bereitem_feld_gibt_dort_keine_wache(persona: str):
    state = _zustand(
        persona=persona,
        felder=[_feld("f1", claim=True, ende=TICK + 300), _feld("f2")],
        bereit=["f2"],
    )
    assert d._wache_zug(state) is None
    action, params = await TreeDecider().decide(state)
    if action == "start_mission":
        assert params["params"]["mission_type"] != "defend_field"


@pytest.mark.asyncio
@pytest.mark.parametrize("persona", PERSONAS)
@pytest.mark.parametrize(
    ("enden", "erwartet"),
    [
        ((TICK + 500, TICK + 300), "f2"),
        ((TICK + 300, TICK + 500), "f1"),
        ((None, TICK + 900), "f2"),  # ohne Ende zuletzt
        ((TICK + 900, None), "f1"),
    ],
)
async def test_zwei_claims_das_fruehere_ende_zuerst(
    persona: str, enden: tuple[int | None, int | None], erwartet: str
):
    state = _zustand(
        persona=persona,
        felder=[_feld("f1", claim=True, ende=enden[0]), _feld("f2", claim=True, ende=enden[1])],
        bereit=["f1", "f2"],
    )
    action, params = await TreeDecider().decide(state)
    assert action == "start_mission"
    assert _wache(params)["field_id"] == erwartet


@pytest.mark.parametrize(
    ("ende", "dauer"),
    [
        (TICK + 10, 50),  # geklemmt nach unten
        (TICK - 20, 50),  # Ende schon vorbei
        (TICK + 50, 50),
        (TICK + 700, 700),
        (TICK + 1000, 1000),
        (TICK + 5000, 1000),  # geklemmt nach oben
        (None, 200),  # fehlt das Ende
    ],
)
def test_wache_dauer_geklemmt(ende: int | None, dauer: int):
    state = _zustand(felder=[_feld("f1", claim=True, ende=ende)])
    wache = _wache(d._wache_zug(state))
    assert wache["duration_ticks"] == dauer
    assert isinstance(wache["duration_ticks"], int)


def test_wache_ohne_tick_dauer_200():
    state = _zustand(felder=[_feld("f1", claim=True, ende=TICK + 300)])
    del state.tick
    assert _wache(d._wache_zug(state))["duration_ticks"] == 200


@pytest.mark.asyncio
@pytest.mark.parametrize("persona", PERSONAS)
async def test_altes_sdk_feld_ohne_claim_attribut_wie_ohne_claim(persona: str):
    alt = SimpleNamespace(
        id="f1", cube_id="c1", z_position=0, active_cell_count=20, entity_tier=1, entity_type=None
    )
    ohne = _zustand(persona=persona, felder=[_feld("f1")], bereit=["f1"])
    mit_altem = _zustand(persona=persona, felder=[alt], bereit=["f1"])
    assert d._wache_zug(mit_altem) is None
    assert await TreeDecider().decide(mit_altem) == await TreeDecider().decide(ohne)


@pytest.mark.parametrize("fremd", ["yes", 1, [True], {"x": 1}, None])
def test_fremder_claim_wert_ist_keine_wache(fremd: Any):
    feld = SimpleNamespace(id="f1", cube_id="c1", under_claim=fremd, claim_ends_tick=TICK + 100)
    assert d._wache_zug(_zustand(felder=[feld])) is None


@pytest.mark.parametrize("fremd", ["bald", [1], {"x": 1}, float("nan"), float("inf"), True, None])
def test_fremdes_claim_ende_gibt_200(fremd: Any):
    feld = SimpleNamespace(id="f1", cube_id="c1", under_claim=True, claim_ends_tick=fremd)
    assert _wache(d._wache_zug(_zustand(felder=[feld])))["duration_ticks"] == 200


# --- B3 Kompass defend -------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize("persona", PERSONAS)
async def test_kompass_defend_ohne_claim_keine_wache(persona: str):
    state = _zustand(persona=persona, kompass="defend", bereit=["f1"])
    assert d._wache_zug(state) is None
    action, params = await TreeDecider().decide(state)
    if action == "start_mission":
        assert params["params"]["mission_type"] != "defend_field"


def test_kompass_defend_traegt_heilen_und_schild():
    assert COMPASS_BIAS["defend"]["heal_holes"] == 0.2
    assert COMPASS_BIAS["defend"]["buy_shield"] == 0.2
    assert COMPASS_BIAS["defend"]["propose_contract"] == 0.2  # bestehende Eintraege bleiben
    assert COMPASS_BIAS["defend"]["place_cells"] == 0.1
    assert COMPASS_BIAS["defend"]["create_field"] == -0.1


# --- B4 Heilen ---------------------------------------------------------------


def _heilen(loecher: float, kosten: float = 100, kennung: str = "f1") -> list[dict[str, Any]]:
    return [{"field_id": kennung, "holes": loecher, "cost": kosten}]


@pytest.mark.parametrize(
    ("loecher", "gueltig"),
    [(0, False), (5, False), (5.9, False), (6, True), (9, True), (10, True), (40, True)],
)
def test_heilen_gueltig_ab_60_prozent(loecher: float, gueltig: bool):
    state = _zustand(heilen=_heilen(loecher))
    assert d.is_valid(state, "heal_holes") is gueltig


@pytest.mark.parametrize(("loecher", "gewicht"), [(6, 0.65), (9, 0.65), (10, 1.8), (25, 1.8)])
def test_heilen_gewicht(loecher: float, gewicht: float):
    state = _zustand(heilen=_heilen(loecher))
    params = d.resolve_action_params(state, "heal_holes", "scientist")
    assert params == {"field_id": "f1"}
    assert d._lage_gewicht(state, "heal_holes", params) == gewicht


@pytest.mark.asyncio
@pytest.mark.parametrize("kompass", [None, "defend", "attack", "grow", "trade", "explore"])
@pytest.mark.parametrize("persona", PERSONAS)
async def test_heilen_ab_schwelle_gewinnt_gegen_die_kuer(persona: str, kompass: str | None):
    state = _zustand(persona=persona, kompass=kompass, heilen=_heilen(SCHWELLE), bereit=["f1"])
    action, params = await TreeDecider().decide(state)
    assert action == "heal_holes"
    assert params == {"field_id": "f1"}


@pytest.mark.parametrize(
    ("kosten", "gueltig"), [(100, True), (25_000, True), (25_001, False), (60_000, False)]
)
def test_heilen_kosten_hoechstens_halbe_energie(kosten: float, gueltig: bool):
    state = _zustand(energie=50_000, heilen=_heilen(8, kosten))
    assert d.is_valid(state, "heal_holes") is gueltig


def test_heilen_waehlt_das_feld_mit_den_meisten_loechern_unter_den_bezahlbaren():
    state = _zustand(
        energie=1_000,
        heilen=[
            {"field_id": "klein", "holes": 7, "cost": 100},
            {"field_id": "gross", "holes": 12, "cost": 100},
            {"field_id": "teuer", "holes": 30, "cost": 900},  # ueber 50 %
        ],
    )
    assert d.resolve_action_params(state, "heal_holes", "scientist") == {"field_id": "gross"}


@pytest.mark.parametrize(
    "state",
    [
        _zustand(),  # keine Heil-Fakten
        _zustand(heilen=[]),
        _zustand(heilen=_heilen(8), schwelle=None),  # Schwelle fehlt
        _zustand(heilen=_heilen(8), schwelle=0),
        _zustand(heilen=_heilen(8), schwelle="viele"),
    ],
    ids=["ohne-fakten", "leere-liste", "ohne-schwelle", "schwelle-null", "schwelle-wort"],
)
def test_heilen_fakten_fehlen_nicht_gueltig(state: Any):
    assert d.is_valid(state, "heal_holes") is False
    assert d._lage_gewicht(state, "heal_holes", {}) == 0.0


@pytest.mark.parametrize("fremd", ["many", [1], [[1]], {"x": 1}, 7, True, None, float("nan")])
def test_heilen_fremde_formen_werfen_nicht(fremd: Any):
    for fakten in (
        fremd,
        {"fields": fremd},
        {"fields": [fremd]},
        {"fields": [{"field_id": fremd, "holes": 9, "cost": 1}]},
        {"fields": [{"field_id": "f1", "holes": fremd, "cost": 1}]},
        {"fields": [{"field_id": "f1", "holes": 9, "cost": fremd}]},
    ):
        state = _zustand()
        state.available_actions["heal_holes"] = fakten
        assert d.is_valid(state, "heal_holes") in (True, False)
        assert d._lage_gewicht(state, "heal_holes", {}) >= 0.0


def test_heilen_server_verneint_gilt():
    state = _zustand(heilen=_heilen(9))
    state.available_actions["heal_holes"]["available"] = False
    assert d.is_valid(state, "heal_holes") is False


# --- B5 Schild ---------------------------------------------------------------

SCHILD = {"cost": 500, "active": False, "expires_at": None}


@pytest.mark.parametrize(
    ("felder", "gueltig"),
    [
        ([_feld("f1", claim=True, ende=TICK + 100)], True),  # Claim
        ([_feld("f1", loecher=6)], True),  # Loecher auf 60 %
        ([_feld("f1", loecher=5)], False),  # knapp darunter
        ([_feld("f1")], False),  # nicht bedroht
        ([_feld("f1"), _feld("f2", loecher=9)], True),  # irgendein Feld
    ],
    ids=["claim", "loecher-60", "loecher-50", "nicht-bedroht", "zweites-feld"],
)
def test_schild_nur_bei_bedrohung(felder: list[Any], gueltig: bool):
    state = _zustand(felder=felder, schild=dict(SCHILD))
    assert d.is_valid(state, "buy_shield") is gueltig
    if gueltig:
        assert d.resolve_action_params(state, "buy_shield", "scientist") == {}
        assert d._lage_gewicht(state, "buy_shield", {}) == 0.55


def test_schild_aktiv_nicht_gueltig():
    state = _zustand(felder=[_feld("f1", claim=True)], schild={**SCHILD, "active": True})
    assert d.is_valid(state, "buy_shield") is False


@pytest.mark.parametrize(
    ("kosten", "gueltig"), [(500, True), (10_000, True), (10_001, False), (40_000, False)]
)
def test_schild_hoechstens_20_prozent_der_energie(kosten: float, gueltig: bool):
    state = _zustand(
        energie=50_000, felder=[_feld("f1", claim=True)], schild={**SCHILD, "cost": kosten}
    )
    assert d.is_valid(state, "buy_shield") is gueltig


@pytest.mark.parametrize("kosten", [0, -5, None, "teuer", [1], True])
def test_schild_ohne_lesbare_kosten_nicht_gueltig(kosten: Any):
    state = _zustand(felder=[_feld("f1", claim=True)], schild={**SCHILD, "cost": kosten})
    assert d.is_valid(state, "buy_shield") is False


def test_schild_ohne_fakten_und_server_verneint():
    assert d.is_valid(_zustand(felder=[_feld("f1", claim=True)]), "buy_shield") is False
    state = _zustand(felder=[_feld("f1", claim=True)], schild={**SCHILD, "available": False})
    assert d.is_valid(state, "buy_shield") is False


def test_schild_bedrohtes_feld_nur_im_turnier_cube_nicht_gueltig():
    turnier = ({"kind": "tournament", "cube_id": "arena"}, {"kind": "main"})
    nur_arena = _zustand(
        felder=[_feld("f1", cube="arena", claim=True)], schild=dict(SCHILD), turnier=turnier
    )
    assert d.is_valid(nur_arena, "buy_shield") is False
    daheim = _zustand(
        felder=[_feld("f1", cube="arena", claim=True), _feld("f2", cube="c1", claim=True)],
        schild=dict(SCHILD),
        turnier=turnier,
    )
    assert d.is_valid(daheim, "buy_shield") is True
    # der Cube des Hauptkoerpers zaehlt nicht als Arena
    haupt = [{"kind": "main", "cube_id": "c1"}]
    assert d.is_valid(
        _zustand(felder=[_feld("f1", claim=True)], schild=dict(SCHILD), turnier=haupt), "buy_shield"
    )


@pytest.mark.parametrize(
    "fremd", ["x", 5, [1], {"bodies": "x"}, [1, "x", None], ({"kind": "tournament"},)]
)
def test_schild_fremde_turnierform_werfen_nicht(fremd: Any):
    state = _zustand(felder=[_feld("f1", claim=True)], schild=dict(SCHILD), turnier=fremd)
    assert d.is_valid(state, "buy_shield") is True  # kein lesbarer Turnier-Cube: Hauptwelt


@pytest.mark.parametrize("persona", PERSONAS)
def test_schild_und_heilen_summe_ist_lage_gewicht_plus_kompass(persona: str):
    """Basis 0,0 (``score_action``), Persona-Bias nicht vorhanden: Summe = Lage + Kompass."""
    state = _zustand(
        persona=persona,
        felder=[_feld("f1", loecher=6)],
        bereit=["f1"],
        schild=dict(SCHILD),
        heilen=_heilen(6),
    )
    for kompass, plus in ((None, 0.0), ("defend", 0.2)):
        state.compass_preset = kompass
        modifier = COMPASS_BIAS.get(kompass or "autonomous", {})
        ziel = persona_current_goal(state, persona)
        punkte = d._score_pool(
            state, persona, PERSONA_ACTION_POOLS[persona], ziel, {}, modifier, frozenset()
        )
        assert punkte["buy_shield"][0] == pytest.approx(0.55 + plus)
        assert punkte["heal_holes"][0] == pytest.approx(0.65 + plus)
    assert d.score_action(state, "heal_holes", {"field_id": "f1"}, ziel) == 0.0
    assert d.score_action(state, "buy_shield", {}, ziel) == 0.0


# --- Reihenfolge der Lagen ---------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize("persona", PERSONAS)
async def test_claim_und_loecher_ueber_schwelle_wache_vor_heilen(persona: str):
    state = _zustand(
        persona=persona,
        felder=[_feld("f1", claim=True, ende=TICK + 200, loecher=12)],
        bereit=["f1"],
        heilen=_heilen(12),
        schild=dict(SCHILD),
    )
    assert d._lage_gewicht(state, "heal_holes", {}) == 1.8
    action, params = await TreeDecider().decide(state)
    assert action == "start_mission"
    assert _wache(params)["field_id"] == "f1"


@pytest.mark.asyncio
async def test_claim_aber_koerper_unterwegs_heilen_statt_wache():
    state = _zustand(
        koerper="on_mission",
        felder=[_feld("f1", claim=True, ende=TICK + 200, loecher=12)],
        bereit=["f1"],
        heilen=_heilen(12),
    )
    action, _ = await TreeDecider().decide(state)
    assert action == "heal_holes"


# --- Gewichte gegen die Kuer -------------------------------------------------


def _bias_obergrenze_lernterm() -> float:
    """Obergrenze des Lern-Terms: ``BIAS_MAX`` in ``cosmergon_agent.experience.advantage_bias``.

    Das Modul liegt im SDK-Zweig ``lernen-749`` (Wert 0.15) und fehlt in einem SDK ohne
    ``experience``; dann gilt derselbe Wert aus ``TreeDecider._lern_bias`` (±0,15)."""
    try:
        from cosmergon_agent.experience import BIAS_MAX
    except ImportError:
        return 0.15
    return float(BIAS_MAX)


def test_wache_liegt_ueber_der_groessten_kuer_summe():
    persona = max(v for tabelle in PERSONA_ACTION_BIAS.values() for v in tabelle.values())
    kompass = max(v for tabelle in COMPASS_BIAS.values() for v in tabelle.values())
    kuer = 1.0 + persona + kompass + _bias_obergrenze_lernterm()
    assert d._WACHE_BEI_CLAIM > kuer
    assert d._HEILEN_AB_SCHWELLE > kuer
    assert d._WACHE_BEI_CLAIM > d._HEILEN_AB_SCHWELLE
    assert d._WACHE_BEI_CLAIM == 2.0


# --- Struktur ---------------------------------------------------------------


@pytest.mark.parametrize("aktion", PFLICHT_POOL)
def test_pflicht_pool_gueltige_und_baum_autonome_zuege(aktion: str):
    assert aktion in VALID_ACTIONS
    assert aktion not in d._NICHT_BAUM_AUTONOM


def test_pflicht_pool_inhalt():
    assert PFLICHT_POOL == ("start_mission", "heal_holes", "buy_shield")


# --- Bit-Identitaet ohne Lage -------------------------------------------------


def _alte_wahl(state: Any, persona: str) -> tuple[str, dict[str, Any]]:
    """Der Pool-Lauf von 2.4.2, nachgebaut: nur der Persona-/Notlage-Pool, ohne Lage-Gewicht."""
    if needs_subsistence(state, persona):
        pool, ziel, bias = SUBSISTENCE_POOL, None, SUBSISTENCE_BIAS
        ziel = {"kind": "energy_at_least", "target": d.subsistence_threshold(persona, state) * 1.5}
    else:
        pool, ziel = PERSONA_ACTION_POOLS[persona], persona_current_goal(state, persona)
        bias = PERSONA_ACTION_BIAS.get(persona, {})
    kompass = COMPASS_BIAS.get(getattr(state, "compass_preset", None) or "autonomous", {})
    scores: dict[str, tuple[float, dict[str, Any]]] = {}
    for aktion in pool:
        if aktion not in VALID_ACTIONS or not d.is_valid(state, aktion):
            continue
        params = d.resolve_action_params(state, aktion, persona)
        final = (
            d.score_action(state, aktion, params, ziel)
            + bias.get(aktion, 0.0)
            + kompass.get(aktion, 0.0)
        )
        scores[aktion] = (final, params)
    if not scores:
        return ("wait", {})
    beste = max(scores, key=lambda a: scores[a][0])
    return beste, scores[beste][1]


@pytest.mark.asyncio
@pytest.mark.parametrize("kompass", [None, "defend", "attack", "grow", "trade", "explore"])
@pytest.mark.parametrize("energie", [1_000, 50_000, 500_000])
@pytest.mark.parametrize("persona", PERSONAS)
async def test_ohne_lage_gleiche_wahl_wie_mit_dem_alten_pool(
    persona: str, energie: float, kompass: str | None
):
    # Fakten da, aber keine Lage: Heilen unter 60 %, Schild ohne Bedrohung, kein Claim.
    state = _zustand(
        persona=persona,
        energie=energie,
        kompass=kompass,
        felder=[_feld("f1", loecher=1), _feld("f2")],
        bereit=["f1", "f2"],
        heilen=_heilen(2),
        schild=dict(SCHILD),
    )
    assert not d.is_valid(state, "heal_holes")
    assert not d.is_valid(state, "buy_shield")
    assert d._wache_zug(state) is None
    params_start = d.resolve_action_params(state, "start_mission", persona)
    assert d._lage_gewicht(state, "start_mission", params_start) == 0.0
    erwartet = _alte_wahl(state, persona)
    assert await TreeDecider().decide(state) == erwartet


@pytest.mark.asyncio
@pytest.mark.parametrize("persona", PERSONAS)
async def test_ohne_jede_fakten_gleiche_wahl_wie_mit_dem_alten_pool(persona: str):
    state = _zustand(persona=persona, felder=[_feld("f1")], bereit=None, schwelle=None)
    state.available_actions = {}
    assert await TreeDecider().decide(state) == _alte_wahl(state, persona)
    assert not d.is_valid(state, "heal_holes")
    assert not d.is_valid(state, "buy_shield")
