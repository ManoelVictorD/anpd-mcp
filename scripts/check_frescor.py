#!/usr/bin/env python3
"""check_frescor.py — onda 6: dado vencido falha agendado, sem push.
data/snapshot.json gerado_em >90 dias = re-curar nas fontes."""

import json
import sys
from datetime import date
from pathlib import Path

dados = json.loads(Path("data/snapshot.json").read_text(encoding="utf-8"))
idade = (date.today() - date.fromisoformat(dados["gerado_em"])).days
print(f"gerado_em={dados['gerado_em']} idade={idade}d (limite 90d)")
if not 0 <= idade <= 90:
    print("FRESCOR VENCIDO: re-curar nas fontes oficiais.")
    sys.exit(1)
print("OK: dados dentro da validade de revisao.")
