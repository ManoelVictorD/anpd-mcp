#!/usr/bin/env python3
"""Teclado em uso (ESP-16): skip link com ancora real, foco visivel e
movimento reduzido no HTML servido (+ CSS externo). Falha se regredir."""
import pathlib, re, sys
raiz = pathlib.Path(__file__).resolve().parent.parent
alvos = [raiz / "index.html", raiz / "public/index.html", raiz / "docs/index.html"]
alvo = next((a for a in alvos if a.exists()), None)
if alvo is None:
    print("sem index.html"); sys.exit(1)
html = alvo.read_text(encoding="utf-8", errors="ignore")
css = alvo.parent / "elevacao-a11y.css"
texto = html + (css.read_text(encoding="utf-8", errors="ignore") if css.exists() else "")
erros = []
if "skip-link" not in texto: erros.append("sem skip link")
m = re.search(r'class="skip-link" href="#([^"]+)"', html)
if m and f'id="{m.group(1)}"' not in html: erros.append("skip link sem ancora real")
if ":focus-visible" not in texto: erros.append("sem foco visivel")
if "prefers-reduced-motion" not in texto: erros.append("sem movimento reduzido")
if 'lang=' not in html.split(">", 1)[0] and "<html" in html: erros.append("sem lang")
positivos = re.findall(r'tabindex="[1-9]', html)
if positivos: erros.append("tabindex positivo quebra a ordem natural")
if erros:
    print("teclado:", "; ".join(erros)); sys.exit(1)
print("teclado ok: skip link com ancora, foco visivel, movimento reduzido")
