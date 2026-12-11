#!/usr/bin/env python3
"""Atualização versionada do snapshot da ANPD.

O snapshot é CURADO: a ANPD não publica uma API oficial com estes dados,
então a atualização é um passo humano assistido — este script faz a parte
mecânica (nova versão, diff contra a anterior, validação) e deixa a coleta
dos fatos para quem atualiza, com a fonte de cada fato registrada.

Uso:
    python scripts/update_snapshot.py --nova-versao 2026.12.18 --notas "CP 03/2026: minuta final publicada"
    python scripts/update_snapshot.py --diff  # mostra o diff da versão atual contra a anterior (git)

O fluxo completo está em data/README.md. Depois de rodar:
    1. python scripts/check_data.py
    2. python scripts/sync_demo_data.py
    3. pytest -q
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


def _git_show(versao_ref: str, caminho: str) -> dict | None:
    # Script local do operador; versao_ref é sempre "HEAD" (ver main()).
    # noqa: S603, S607 — comando fixo, sem entrada externa.
    try:
        out = subprocess.run(  # noqa: S603
            ["git", "show", f"{versao_ref}:{caminho}"],  # noqa: S607
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        return json.loads(out)
    except Exception:
        return None


def diff_snapshots(antigo: dict, novo: dict) -> dict:
    """Diff por id: adicionados, alterados, removidos."""
    mapa_antigo = {r["id"]: r for r in antigo.get("registros", [])}
    mapa_novo = {r["id"]: r for r in novo.get("registros", [])}
    adicionados = sorted(set(mapa_novo) - set(mapa_antigo))
    removidos = sorted(set(mapa_antigo) - set(mapa_novo))
    alterados = sorted(i for i in set(mapa_antigo) & set(mapa_novo) if mapa_antigo[i] != mapa_novo[i])
    return {
        "adicionados": len(adicionados),
        "alterados": len(alterados),
        "removidos": len(removidos),
        "ids_adicionados": adicionados,
        "ids_alterados": alterados,
        "ids_removidos": removidos,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Atualização versionada do snapshot.")
    parser.add_argument("--nova-versao", help="Nova versão (formato AAAA.MM.DD).")
    parser.add_argument("--notas", default="", help="Notas da atualização (vão para o meta).")
    parser.add_argument("--diff", action="store_true", help="Mostra o diff contra o HEAD do git e sai.")
    args = parser.parse_args()
    raiz = Path(__file__).resolve().parent.parent
    snap_path = raiz / "data" / "snapshot.json"
    meta_path = raiz / "data" / "snapshot.meta.json"
    novo = json.loads(snap_path.read_text(encoding="utf-8"))

    if args.diff:
        antigo = _git_show("HEAD", "data/snapshot.json")
        if antigo is None:
            print("Sem versão anterior no git (primeira versão).")
            return 0
        d = diff_snapshots(antigo, novo)
        print(json.dumps(d, ensure_ascii=False, indent=2))
        return 0

    if not args.nova_versao:
        parser.error("--nova-versao é obrigatório (ou use --diff).")
    import re

    if not re.fullmatch(r"\d{4}\.\d{2}\.\d{2}", args.nova_versao):
        print("ERRO: versão deve ser AAAA.MM.DD (ex.: 2026.12.18)")
        return 1

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    antigo = _git_show("HEAD", "data/snapshot.json")
    d = (
        diff_snapshots(antigo, novo)
        if antigo
        else {"adicionados": len(novo["registros"]), "alterados": 0, "removidos": 0}
    )
    if antigo is None:
        print("Aviso: sem versão anterior no git — diff tratado como primeira versão.")

    novo["versao"] = args.nova_versao
    for registro in novo["registros"]:
        registro["versao"] = args.nova_versao
    snap_path.write_text(json.dumps(novo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    from collections import Counter

    meta.update(
        {
            "versao": args.nova_versao,
            "versao_anterior": meta.get("versao"),
            "gerado_em": args.nova_versao.replace(".", "-"),
            "total_registros": len(novo["registros"]),
            "por_tipo": dict(Counter(r["tipo"] for r in novo["registros"])),
            "diff": {
                "adicionados": d["adicionados"],
                "alterados": d["alterados"],
                "removidos": d["removidos"],
                "ids_adicionados": d.get("ids_adicionados", []),
                "ids_alterados": d.get("ids_alterados", []),
                "ids_removidos": d.get("ids_removidos", []),
                "nota": args.notas or "Atualização versionada do snapshot.",
            },
        }
    )
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"snapshot atualizado para {args.nova_versao}: +{d['adicionados']} ~{d['alterados']} -{d['removidos']}")
    print("Próximos passos: python scripts/check_data.py && python scripts/sync_demo_data.py && pytest -q")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
