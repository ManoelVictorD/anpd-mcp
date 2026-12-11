#!/usr/bin/env python3
"""Valida o snapshot da ANPD (esquema, fontes, datas, coerência do diff).

Uso: python scripts/check_data.py [--data-dir data]
Saída 0 = snapshot válido; 1 = problemas encontrados (lista todos).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from anpd_mcp.snapshot import validar_snapshot  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida o snapshot da ANPD.")
    parser.add_argument("--data-dir", default="data")
    args = parser.parse_args()
    data_dir = Path(args.data_dir)

    problemas: list[str] = []
    try:
        dados = json.loads((data_dir / "snapshot.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        print("ERRO: data/snapshot.json não encontrado")
        return 1
    except json.JSONDecodeError as e:
        print(f"ERRO: snapshot.json inválido: {e}")
        return 1
    problemas.extend(validar_snapshot(dados))

    try:
        meta = json.loads((data_dir / "snapshot.meta.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        print("ERRO: data/snapshot.meta.json não encontrado")
        return 1
    except json.JSONDecodeError as e:
        print(f"ERRO: snapshot.meta.json inválido: {e}")
        return 1

    if meta.get("versao") != dados.get("versao"):
        problemas.append(f"versão divergente: snapshot={dados.get('versao')} meta={meta.get('versao')}")
    if meta.get("total_registros") != len(dados.get("registros", [])):
        problemas.append("meta.total_registros diverge do número de registros")
    por_tipo = meta.get("por_tipo", {})
    for tipo, total in por_tipo.items():
        real = sum(1 for r in dados["registros"] if r.get("tipo") == tipo)
        if real != total:
            problemas.append(f"meta.por_tipo[{tipo}]={total}, real={real}")

    if problemas:
        print(f"snapshot INVÁLIDO ({len(problemas)} problema(s)):")
        for p in problemas:
            print(f"  - {p}")
        return 1
    print(f"snapshot OK: versão {dados['versao']}, {len(dados['registros'])} registros")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
