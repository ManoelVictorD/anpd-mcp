# CHANGELOG — anpd-mcp

## [Não publicado]

### Adicionado
- Elevações ESP-01–21 aplicadas (especialistas 2026-12-18): documentação de produto/arquitetura/privacidade/SLO/rollback, release fechada com SBOM e atestação, acessibilidade de teclado, lint/format reais e dependências vigiadas.

## 1.0.0 — 2026-12-11

- Servidor MCP (Python, `mcp==2.3.0`) com 9 tools: busca, sanções,
  dosimetria (CP 03/2026), consultas públicas, guias, estatísticas de
  incidentes, prazo do art. 48 da LGPD, temas prioritários e snapshot info.
- Snapshot versionado `2026.12.11` com 24 registros (fonte, data e versão).
- Validação Pydantic por tool (M1), rate limit 120/min por tool (M2),
  teto de resposta (M3), saída sanitizada contra prompt injection (M4).
- 47 testes (inclui E2E MCP real stdio + Streamable HTTP) e fuzz com Atheris.
- Demo no GitHub Pages com playground de consulta.
- Baseline de segurança A1–A51 aplicada; CI com Gitleaks (trava A51),
  TruffleHog `--verify`, CodeQL, Semgrep, Trivy, SBOM, Scorecard, ZAP DAST
  e Socket Firewall.

## 1.0.1 — 2026-12-11

- `atheris==2.3.0` → `3.1.0`: a versão 2.3.0 não tem wheel para Python 3.12
  e a compilação de fonte falha (`PRECALL` removido no CPython 3.12).
  O CI falhava em build + testes, fuzz e socket com a mesma causa raiz.
