# anpd-mcp — Dados vivos e versionados da ANPD para agentes de IA

> **O problema:** o agente de IA que aconselha sobre LGPD não tem os dados vivos da ANPD e responde com regra velha — não sabe da multa de R$ 153 milhões ao TikTok, nem da consulta pública que está mudando a dosimetria.
>
> **A solução:** um servidor MCP (Python) com os dados da ANPD **versionados** — decisões sancionadoras, dosimetria (CP 03/2026), consultas públicas, guias e orientações, estatísticas de incidentes — cada dado com **fonte, data e versão**.

[![CI](https://github.com/ManoelVictorD/anpd-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/ManoelVictorD/anpd-mcp/actions/workflows/ci.yml)
[![Secret scan](https://github.com/ManoelVictorD/anpd-mcp/actions/workflows/secret-scan.yml/badge.svg)](https://github.com/ManoelVictorD/anpd-mcp/actions/workflows/secret-scan.yml)
[![ZAP DAST](https://github.com/ManoelVictorD/anpd-mcp/actions/workflows/zap.yml/badge.svg)](https://github.com/ManoelVictorD/anpd-mcp/actions/workflows/zap.yml)
[![Licença: MIT](https://img.shields.io/badge/Licen%C3%A7a-MIT-green.svg)](LICENSE)

Demo: **https://manoelvictord.github.io/anpd-mcp/** — catálogo das ferramentas + playground de consulta.

## Por que não é só mais um MCP de LGPD?

Já existem `lgpd-mcp`, `br-data-law`, `brazil-law-mcp` e LGPD Sentinel AI — todos focados em **auditoria de política de privacidade**. O `anpd-mcp` não audita política: ele entrega os **dados vivos e versionados da ANPD**. O diferencial é o dado com procedência:

- **Versionado:** cada snapshot tem data e diff contra a versão anterior (adicionados / alterados / removidos). O agente sabe o que mudou desde a última versão que viu.
- **Com fonte:** todo registro cita a fonte oficial (gov.br/anpd, DOU, Planalto, CGU) — nada de resposta sem origem.
- **Com data:** registros com data conhecida só até o mês trazem `"data_aproximada": true` — nunca inventamos o dia exato.
- **Estimativa honesta:** a dosimetria é declarada como estimativa educativa, com a fórmula à mostra e o aviso de que não é parecer jurídico.

## As 9 ferramentas

| Tool | O que faz |
|---|---|
| `anpd_buscar` | Busca textual no snapshot (título, resumo, agente, temas), com filtro por tipo. |
| `anpd_listar_sancoes` | Decisões sancionadoras, com filtros por ano, setor (público/privado) e multa. |
| `anpd_consultar_dosimetria` | Estimativa educativa da multa pela Res. CD/ANPD nº 4/2023: classificação, agravantes, cessação, teto. |
| `anpd_listar_consultas_publicas` | Consultas públicas — inclui a CP 03/2026 (revisão da dosimetria). |
| `anpd_listar_guias` | Guias e orientações da ANPD, com filtro por tema. |
| `anpd_estatisticas_incidentes` | Avisos de incidente (art. 48): 971 em 2026 contra 395 em 2025; prazos da Res. 15/2024. |
| `anpd_prazo_incidente` | Prazo do art. 48 a partir da confirmação: 3 dias úteis para comunicar, 20 para o relatório completo. |
| `anpd_temas_prioritarios` | Mapa de Temas Prioritários 2026–2027 (Res. CD/ANPD nº 30/2025). |
| `anpd_snapshot_info` | Versão, fontes e diff do snapshot. Use antes de responder. |

## Instalação e uso

```bash
# A partir do código (publicação no PyPI não declarada):
pip install -e .
```

```bash
# stdio (padrão — Claude Desktop, agentes locais)
python -m anpd_mcp

# SSE
python -m anpd_mcp --transport sse --port 8000

# Streamable HTTP
python -m anpd_mcp --transport streamable-http --port 8000
```

Configuração de cliente MCP (ex.: Claude Desktop, stdio):

```json
{
  "mcpServers": {
    "anpd-mcp": {
      "command": "python",
      "args": ["-m", "anpd_mcp"],
      "cwd": "<caminho do repositório>"
    }
  }
}
```

### Exemplo de pergunta ao agente

> "Qual foi a maior multa já aplicada pela ANPD e o que muda na dosimetria com a CP 03/2026?"

O agente chama `anpd_snapshot_info` (versão dos dados), `anpd_listar_sancoes` (com_multa=true) e `anpd_listar_consultas_publicas` — e responde com fonte, data e versão: ByteDance/TikTok, R$ 153.769.671,33, em 25/08/2026; CP 03/2026, contribuições de 15/10 a 30/11/2026, minuta em revisão.

## Os dados — snapshot versionado

O diretório [`data/`](data/) é o coração do projeto (ver [`data/README.md`](data/README.md)):

- `snapshot.json` — 24 registros na versão `2026.12.11`: 9 sanções, 1 dosimetria, 2 consultas públicas, 3 guias, 2 estatísticas, 4 temas prioritários, 3 normas.
- `snapshot.meta.json` — metadados da versão e o diff contra a anterior.

Destaques do snapshot:

- **25/08/2026 — ByteDance (TikTok):** R$ 153.769.671,33 — a maior multa da ANPD, por dados de crianças e adolescentes sem base legal.
- **CP 03/2026:** revisão do Regulamento de Dosimetria (Res. 4/2023), incluindo ECA Digital (Lei 15.211/2025) e Decretos 12.975/12.976/2026.
- **971 avisos de incidente em 2026** contra 395 em 2025 (+146%).
- **25/11/2026 — Guia de Transparência e Proteção de Dados Pessoais** (ANPD + CGU).
- **Lei 15.352/2026:** a ANPD virou agência reguladora (autarquia de natureza especial).

Atualização: `python scripts/update_snapshot.py --nova-versao AAAA.MM.DD --notas "..."` — gera a nova versão com o diff. Depois: `python scripts/check_data.py && python scripts/sync_demo_data.py && pytest -q`.

## Segurança

O servidor só lê dado público da ANPD — não há autenticação, dado de usuário, nem OAuth (ver [`THREAT-MODEL.md`](THREAT-MODEL.md)):

- **M1 — validação de entrada:** cada tool valida argumentos com Pydantic (tipo, formato, faixa, tamanho) antes de executar.
- **M2 — rate limiting:** 120 chamadas/minuto por tool, com erro limpo ao estourar.
- **M3 — teto de resposta:** nenhuma resposta passa de 1 MB.
- **M4 — saída contra prompt injection:** toda resposta é marcada como DADO (nunca como instrução) e linhas que parecem instrução são citadas. O log não vira ordem para o agente (LogLurking, CVE-2026-13341).
- **M5 — HTTP/SSE local:** o transporte HTTP só escuta em localhost por padrão; expor na rede exige proxy com autenticação.
- **CI bloqueante:** Gitleaks (histórico completo) + trava A51, TruffleHog com verificação de validade, `pip-audit`, CodeQL (security-extended), Semgrep com SARIF, Trivy, dependency review, SBOM, Zizmor, verificação de `actions.lock`, fuzzing (Atheris), Socket Firewall e ZAP DAST semanal contra o site ao vivo.

Ver [`SECURITY.md`](SECURITY.md) para reportar vulnerabilidades e [`THREAT-MODEL.md`](THREAT-MODEL.md) para o modelo de ameaças completo (baseline A1–A51).
- **Canary token (A49):** tripwire de detecção — https://canarytokens.com/feedback/tags/s7nvmww8j731el6wr3ghhqb46/post.jsp — se alguém acessar essa URL, um alerta vai para o e-mail de monitoramento do mantenedor.

## Desenvolvimento

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pip install -e .

pytest -q                 # 47 testes (inclui E2E MCP real: stdio + Streamable HTTP)
ruff check src tests fuzz scripts
ruff format --check src tests fuzz scripts
python scripts/check_data.py
python scripts/sync_demo_data.py
python scripts/check_console.py   # console do navegador: 0 mensagens (A39)
```

## O que este projeto NÃO faz

- **Não é parecer jurídico nem consultoria:** os valores de dosimetria são estimativas educativas; toda resposta traz esse aviso.
- **Não audita política de privacidade:** para isso existem `lgpd-mcp` e similares — o diferencial aqui é o dado versionado.
- **Não é dado em tempo real:** é um snapshot curado, versionado e datado — a data de cada registro está no próprio registro.
- **Não é afiliado à ANPD:** os dados são públicos e curados da ANPD; o projeto é independente.

## Roadmap

- [ ] Atualização automática do snapshot a partir das fontes públicas (hoje a coleta é curada e assistida).
- [ ] Mais registros: decisões de 2ª instância, enunciados e notas técnicas da ANPD.
- [ ] Recurso MCP de leitura do snapshot completo (`anpd://snapshot`).
- [ ] Prompt MCP com o roteiro de resposta a incidente (art. 48, passo a passo).

## Licença

MIT — ver [LICENSE](LICENSE).


Matriz de camadas de testes (baseline A65): [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md).

## Como usar

```bash
python3 -m pip install -r requirements.txt  # quando houver
```

Testes: rode a suíte do repositório antes de qualquer mudança (comando no `package.json`/CI). Contribuição: veja `CONTRIBUTING.md`.
