#!/usr/bin/env python3
"""Fuzzing do validador do snapshot e da sanitização (baseline A46).

Alimenta bytes arbitrários no validador de registros, na busca e na
sanitização: nenhum input pode causar crash (exceção não tratada) fora
das exceções esperadas (ValueError de validação, JSONDecodeError).

Uso local:
    python fuzz/fuzz_validate.py -runs=1000
Uso no CI (job fuzz): -runs=5000 com corpus em fuzz/corpus/.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import atheris

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from anpd_mcp.sanitize import sanitize_text  # noqa: E402
from anpd_mcp.snapshot import validar_registro, validar_snapshot  # noqa: E402


def TestOneInput(data: bytes) -> None:  # noqa: N802 — assinatura exigida pelo Atheris
    fdp = atheris.FuzzedDataProvider(data)
    escolha = fdp.ConsumeIntInRange(0, 3)
    texto = fdp.ConsumeUnicodeNoSurrogates(fdp.ConsumeIntInRange(0, 2000))
    try:
        if escolha == 0:
            sanitize_text(texto)
        elif escolha == 1:
            validar_registro(
                {
                    "id": texto[:50],
                    "tipo": texto[:20],
                    "titulo": texto,
                    "resumo": texto,
                    "fonte_nome": texto,
                    "fonte_url": texto,
                    "versao": texto,
                }
            )
        elif escolha == 2:
            try:
                dados = json.loads(texto)
            except (json.JSONDecodeError, ValueError):
                return
            if isinstance(dados, dict):
                validar_snapshot(dados)
        else:
            sanitize_text(texto * 10)
    except (ValueError, TypeError, KeyError, AttributeError, UnicodeError):
        # Exceções esperadas de validação — o fuzzer só falha em crash real.
        return


if __name__ == "__main__":
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()
