"""Testes das tools (lógica pura) e do store do snapshot."""

from __future__ import annotations

import json
from datetime import date

import pytest

from anpd_mcp.rate_limit import LIMITER
from anpd_mcp.snapshot import SnapshotStore, calcular_dosimetria, somar_dias_uteis, validar_snapshot
from anpd_mcp.tools import (
    anpd_buscar,
    anpd_consultar_dosimetria,
    anpd_estatisticas_incidentes,
    anpd_listar_consultas_publicas,
    anpd_listar_guias,
    anpd_listar_sancoes,
    anpd_prazo_incidente,
    anpd_snapshot_info,
    anpd_temas_prioritarios,
)
from anpd_mcp.validation import (
    BuscaArgs,
    ConsultasArgs,
    DosimetriaArgs,
    GuiasArgs,
    PrazoArgs,
    SancoesArgs,
)


@pytest.fixture(autouse=True)
def _reset_rate_limit():
    LIMITER.reset()
    yield
    LIMITER.reset()


def _payload(texto: str) -> dict:
    assert texto.startswith("[DADOS DA ANPD")
    corpo = texto.split("\n", 1)[1]
    return json.loads(corpo)


def test_snapshot_valido_e_completo():
    store = SnapshotStore()
    assert store.dados["versao"] == "2026.12.11"
    assert len(store.registros) == 24
    assert validar_snapshot(store.dados) == []
    for registro in store.registros:
        assert registro["fonte_url"].startswith("https://")
        assert registro["versao"]


def test_buscar_tiktok_encontra_multa_recorde():
    out = _payload(anpd_buscar(BuscaArgs(termo="TikTok")))
    assert out["encontrados"] >= 1
    multa = [r for r in out["registros"] if r["id"] == "sancao-bytedance-2026"][0]
    assert multa["valor_multa_brl"] == 153769671.33
    assert multa["fonte_nome"]


def test_buscar_por_tipo():
    out = _payload(anpd_buscar(BuscaArgs(termo="ANPD", tipo="guia")))
    assert out["encontrados"] >= 1
    assert all(r["tipo"] == "guia" for r in out["registros"])


def test_buscar_sem_resultado_nao_quebra():
    out = _payload(anpd_buscar(BuscaArgs(termo="zzzz-nao-existe")))
    assert out["encontrados"] == 0
    assert out["registros"] == []


def test_buscar_limite_respeitado():
    out = _payload(anpd_buscar(BuscaArgs(termo="a", limite=3)))
    assert len(out["registros"]) <= 3


def test_sancoes_filtros():
    out = _payload(anpd_listar_sancoes(SancoesArgs(ano=2026)))
    assert out["encontradas"] >= 1
    assert all(r["data"].startswith("2026") for r in out["registros"])
    out_priv = _payload(anpd_listar_sancoes(SancoesArgs(com_multa=True)))
    assert all((r.get("valor_multa_brl") or 0) > 0 for r in out_priv["registros"])
    assert out_priv["total_multas_brl"] == pytest.approx(153784071.33)


def test_dosimetria_grave_com_teto():
    out = _payload(
        anpd_consultar_dosimetria(DosimetriaArgs(classificacao="grave", faturamento_anual_brl=10_000_000_000))
    )
    # 1% de 10 bi = 100 mi, mas o teto é min(2% do faturamento, R$ 50 mi) = 50 mi.
    assert out["valor_estimado_brl"] == 50_000_000.0
    assert out["teto_legal_brl"] == 50_000_000.0
    assert "ESTIMATIVA EDUCATIVA" in out["aviso"]


def test_dosimetria_agravantes_e_atenuante():
    out = _payload(
        anpd_consultar_dosimetria(
            DosimetriaArgs(
                classificacao="media",
                faturamento_anual_brl=10_000_000,
                reincidencia_especifica=1,
                descumpriu_medida=True,
                cessacao="antes_procedimento",
            )
        )
    )
    # base 0,5% de 10 mi = 50.000; agravantes 10% + 20% = +30% -> 65.000; -75% -> 16.250
    assert out["valor_base_brl"] == 50_000.0
    assert out["agravante_percentual"] == pytest.approx(0.30)
    assert out["valor_estimado_brl"] == pytest.approx(16_250.0)


def test_dosimetria_calculo_direto():
    r = calcular_dosimetria("leve", 1_000_000)
    assert r["valor_base_brl"] == 1_000.0
    assert r["valor_estimado_brl"] == 1_000.0


def test_consultas_publicas_cp03():
    out = _payload(anpd_listar_consultas_publicas(ConsultasArgs()))
    ids = [r["id"] for r in out["registros"]]
    assert "consulta-cp-03-2026" in ids
    cp03 = [r for r in out["registros"] if r["id"] == "consulta-cp-03-2026"][0]
    assert cp03["data_fim"] == "2026-11-30"


def test_guias_tema_lai():
    out = _payload(anpd_listar_guias(GuiasArgs(tema="LAI")))
    assert out["encontrados"] >= 1
    assert any("Transparência" in r["titulo"] for r in out["registros"])


def test_estatisticas_incidentes():
    out = _payload(anpd_estatisticas_incidentes())
    assert out["metricas"]["avisos_incidente_2026"] == 971
    assert out["metricas"]["avisos_incidente_2025"] == 395
    assert out["metricas"]["prazo_comunicacao_dias_uteis"] == 3


def test_prazo_incidente_dias_uteis():
    # 10/12/2026 é quinta-feira. 3 dias úteis: 11/12 (sex), 14/12 (seg), 15/12 (ter).
    out = _payload(anpd_prazo_incidente(PrazoArgs(data_confirmacao=date(2026, 12, 10))))
    assert out["prazo_comunicacao_anpd"] == "2026-12-15"
    assert out["prazo_relatorio_completo"] == "2027-01-14"


def test_prazo_pula_fim_de_semana_e_feriado():
    # 24/12/2026 é quinta; 25/12 é feriado. 3 dias úteis: 28/12, 29/12, 30/12.
    assert somar_dias_uteis(date(2026, 12, 24), 3) == date(2026, 12, 30)


def test_temas_prioritarios_quatro_eixos():
    out = _payload(anpd_temas_prioritarios())
    assert len(out["registros"]) == 4
    eixos = [r["eixo"] for r in out["registros"]]
    assert eixos == [1, 2, 3, 4]


def test_snapshot_info_traz_diff_e_fontes():
    out = _payload(anpd_snapshot_info())
    assert out["versao"] == "2026.12.11"
    assert out["total_registros"] == 24
    assert out["diff"]["adicionados"] == 24
    assert len(out["fontes"]) >= 1
