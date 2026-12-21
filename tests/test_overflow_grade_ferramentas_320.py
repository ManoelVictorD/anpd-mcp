"""Regressão AUD-02 21/12/2026: em 320px o cartão de ferramenta vazava
até 324px (overflow de 4px) porque a grade usava minmax(300px, 1fr)
com main de padding 24px (coluna útil de 272px)."""

from pathlib import Path


def test_grade_ferramentas_minimo_limitado_a_coluna():
    css = (Path(__file__).resolve().parents[1] / "docs/styles.css").read_text(encoding="utf-8")
    assert "minmax(min(300px, 100%), 1fr)" in css
    assert "minmax(300px, 1fr)" not in css
    assert ".cartao-ferramenta {" in css and "min-width: 0;" in css
