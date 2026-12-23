"""Gate ESP-16 (2026-12-22): modo de cores forçadas.

Borda, foco e estado em cores do sistema, sem informação só por fundo.
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
FOLHAS = ["docs/elevacao-a11y.css"]
PAGINAS = [("docs/index.html", "elevacao-a11y.css")]


def test_forced_colors_com_foco_visivel():
    for folha in FOLHAS:
        css = (RAIZ / folha).read_text(encoding="utf-8")
        assert "@media (forced-colors: active)" in css, folha
        bloco = css[css.index("@media (forced-colors: active)") :]
        assert len(bloco) > 400, folha
        for trecho in (
            "border-color: CanvasText",
            "background: Canvas",
            "color: LinkText",
            "color: ButtonText",
            "border: 1px solid ButtonText",
            ":focus-visible",
            "outline: 3px solid Highlight",
            "[aria-current]",
            "color: GrayText",
            '[class*="selo"]',
            '[class*="status"]',
            "canvas",
            "svg",
            "forced-color-adjust: auto",
        ):
            assert trecho in bloco, (folha, trecho)
        assert "forced-color-adjust: none" not in css, folha


def test_pagina_carrega_folha_com_forced_colors():
    for pagina, trecho in PAGINAS:
        html = (RAIZ / pagina).read_text(encoding="utf-8")
        assert trecho in html, pagina


def test_runbook_operacao_completo_sem_travessao():
    from pathlib import Path

    rb = (Path(__file__).resolve().parents[1] / "RUNBOOK.md").read_text(encoding="utf-8")
    for secao in (
        "## Escopo",
        "## Subida local",
        "## Publicação",
        "## Saúde e verificação",
        "## Incidente",
        "## Rollback",
        "## Contatos e papéis",
    ):
        assert secao in rb
    assert "\u2014" not in rb
    assert "canarytoken" not in rb.lower()
