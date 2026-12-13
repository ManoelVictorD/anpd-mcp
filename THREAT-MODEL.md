# THREAT-MODEL.md — anpd-mcp

> Modelo de ameaças e conformidade com a baseline de segurança
> (`~/workspace/seguranca-baseline-projetos.md`, v2.9, A1–A51).
> Categoria do projeto: **servidor MCP (Python, dado público) + site estático
> (demo no Pages)**. Seção 1 integral + controles MCP (M1–M7) + seção 3
> (site estático). A seção 2 (back-end com dados de usuário) **não se
> aplica**: não há conta, banco, nem dado persistido de usuário.

## 1. O que o sistema é (e o que não é)

| Aspecto | Estado |
|---|---|
| Servidor MCP (stdio + SSE + Streamable HTTP) | Sim — 9 tools, só leitura de dado público |
| Dado de usuário (conta, perfil, pagamento) | **Não há** — M6 N/A |
| Autenticação / OAuth | **Não há** — M7 N/A (só dado público; ver §3) |
| Banco de dados | Não há — o dado é um snapshot JSON versionado, local |
| Upload de arquivo / desserialização de dado externo | Não há |
| Execução de código vindo de fora | Não há — nenhuma tool executa shell, SQL ou código |
| Rede de saída do servidor | Não há — o servidor nunca busca URL externa em tempo de execução |

## 2. Atores e superfícies de ataque

| Ator | O que pode fazer | Controle |
|---|---|---|
| Cliente MCP (agente de IA) | Chamar as 9 tools com argumentos arbitrários | M1 validação Pydantic em cada tool; M2 rate limit 120/min; M3 teto de 1 MB; A9/A10 |
| Dado do snapshot (curado) | Chegar ao modelo como texto | M4: saída marcada como DADO + sanitização de linhas que parecem instrução (LogLurking, CVE-2026-13341) |
| Usuário da demo (navegador) | Abrir o Pages, usar o playground | A7 compensação (CSP via meta + frame-buster, sem `frame-ancestors` na meta); A39 console silencioso; sem `innerHTML` com dado externo |
| Atacante de supply-chain | Comprometer dependência (mcp, pydantic, httpx) | A2 pip-audit + Trivy; A4 Dependabot; A17 SHA pins; A34 actions.lock; A36 checagem de lockfile; A47 Socket Firewall |
| Atacante de CI | Injetar texto não confiável em workflow | A34: sem `pull_request_target`, sem interpolação de evento em shell, `persist-credentials: false` |
| Quem encontra uma falha | Reportar | A44 reporte privado + SECURITY.md |

## 3. Decisões de desenho (com motivo)

1. **Sem autenticação no MCP (M7 N/A).** O servidor só serve dado público — não há nada a proteger por login. O transporte HTTP/SSE escuta **só em localhost** por padrão (`--host` diferente de localhost é recusado pelo CLI); expor na rede exige proxy com autenticação — documentado no README e no `__main__.py`. Se um dia houver dado não-público ou OAuth, M7 vira obrigatório e o registro de cliente será fechado/verificado.
2. **Sem dado de usuário (M6 N/A).** Nenhuma tool persiste nada; o rate limit é em memória e por processo; não há log de termos de busca.
3. **Snapshot curado, não fetch em tempo real.** A ANPD não publica API oficial com estes dados; buscar páginas gov.br em tempo de execução traria SSRF, parsing frágil e dado sem versão. O snapshot é versionado, com fonte/data/versão por registro, e a atualização é um passo assistido e validado (`scripts/update_snapshot.py` + `check_data.py`).
4. **Dosimetria como estimativa educativa.** O percentual-base de referência é declarado na resposta (não é a tabela oficial do Anexo da Res. 4/2023) e a resposta traz o aviso de que não é parecer jurídico. A dosimetria está em revisão (CP 03/2026).
5. **Prazos do art. 48 com feriados nacionais apenas.** Feriados estaduais/municipais não entram no cálculo — documentado na resposta da tool e na demo.

## 4. Conformidade com a baseline — item a item

Legenda: ✅ PASSA · ⚠️ P2 com motivo registrado · N/A com motivo.

### Seção 1 — todos os projetos

| Item | Status | Evidência |
|---|---|---|
| A1 Gitleaks bloqueante (histórico completo) | ✅ | Job `gitleaks` no `ci.yml`, `fetch-depth: 0`, sem `continue-on-error` |
| A2 Dependências sem HIGH/CRITICAL | ✅ | `pip-audit` bloqueante + Trivy fs (CRITICAL,HIGH) no CI; `pip-audit -r requirements-dev.txt` local |
| A3 SAST bloqueante | ✅ | CodeQL (security-extended) + Semgrep `--severity ERROR --error`, ambos com SARIF |
| A4 Dependabot alerts + security updates | ✅ | Habilitado na configuração do repo (verificado por API após o push); `dependabot.yml` (pip + github-actions) |
| A5 Secret scanning + push protection | ✅ | Habilitado na configuração do repo (verificado por API após o push) |
| A6 HTTPS em tudo | ✅ | `grep http://` (fora localhost) vazio; snapshot só com `https://` (validado por `check_data.py`) |
| A7 Security headers | ✅ | Pages: N/A (host não permite header) com compensação — CSP via `<meta>` (sem `frame-ancestors`), frame-buster em JS, zero dependência externa |
| A8 Erro sem vazar informação | ✅ | Erros genéricos (`Argumentos inválidos: campo: motivo`); teste adversário cobre |
| A9 Validação de entrada | ✅ | Pydantic em cada tool (M1); testes de validação |
| A10 Resiliência a inconsistência | ✅ | Snapshot validado na carga (falha cedo, com mensagem); busca vazia devolve lista vazia; testes adversários |
| A11 Logs sem dados sensíveis | ✅ | O servidor não loga termos de busca nem conteúdo de tools; sem `print` de dado |
| A12 CI verde no main | ✅ | Verificado por API após o push |
| A13 README + SECURITY.md | ✅ | Ambos na raiz; SECURITY.md com canal de reporte |
| A14 Dependências atualizadas, nada EOL | ✅ | Python 3.12.16 (mínimo vigente, A32); `mcp` 2.3.0, `pydantic` 2.14.4, `httpx` 0.28.1 — sem EOL |
| A15 Branch protection (só status checks, sem PR) | ✅ | Ativada após o push; `required_pull_request_reviews` NÃO exigido; `enforce_admins=false` |
| A16 Dependency review em PRs | ✅ | Job `dependency-review` no `ci.yml` (`fail-on-severity: high`) |
| A17 Actions fixadas por SHA | ✅ | Todas as Actions por SHA completo; verificado por `actions.lock` + zizmor |
| A18 OSSF Scorecard | ✅ | Workflow `scorecard.yml` semanal |
| A19 SARIF + CodeQL estendido | ✅ | CodeQL `security-extended`; Semgrep envia SARIF ao code scanning |
| A20 Timeout e limite de payload | ✅ | MCP SDK: `max_request_body_size` 4 MB no HTTP; tools com teto de 1 MB (M3); sem servidor próprio de longa duração |
| A21 Teste adversário com IA | ✅ | `tests/test_adversarial.py`: 11 vetores de injeção + validação do snapshot; todos passam |
| A22 Resiliência e previsibilidade | ✅ | Snapshot validado na carga; erros tratados; ambiente reproduzível por `requirements*.txt` + `.python-version` |
| A23 Permissões mínimas do CI | ✅ | `permissions: contents: read` no topo e por job; `security-events: write` só onde há SARIF |
| A24 Segurança de container | N/A | Sem Docker neste projeto |
| A25 SBOM + proveniência | ✅ | Job `sbom` (Syft, SPDX) no CI, artefato publicado |
| A26 Plano de resposta a incidente | ✅ | Em SECURITY.md (quem, conter, prazo, comunicar, registrar) |
| A27 Segurança de domínio | N/A | Nenhum domínio próprio neste projeto (só `github.io`) |
| A28 Monitoramento e alerta | ✅ | Alertas do GitHub + ZAP semanal + TruffleHog semanal; sem uptime externo (site estático no Pages) |
| A29 PWA | N/A | Não é PWA |
| A30 Mapa OWASP (Top 10:2025 + API 2023) | ✅ | Achados mapeados: A05 Injection (M1/M4), A03 Supply Chain (A2/A17/A34/A47), A02 Misconfiguration (A7/A39), A09 Logging (A11); nenhum caminho falha aberto (teste adversário) |
| A31 Security Advisor + teste A/B | N/A | Sem Supabase/banco neste projeto |
| A32 Runtime com patch vigente | ✅ | Python 3.12.16 pinado no CI e em `.python-version` (release de segurança de 25/10/2026); Node 24.24.0 no job de console (padrão reforma-mcp) |
| A33 Descompactação segura | N/A | O projeto não extrai arquivos compactados |
| A34 CI com texto não confiável + lockfiles | ✅ | Sem `pull_request_target`; sem interpolação de evento em shell; `persist-credentials: false`; `actions.lock` + job de verificação; zizmor no CI |
| A35 Contas de bot / GitHub Apps | ✅ | Nenhum bot/App com escrita neste repo; segredos de release não existem (sem release assinada) |
| A36 Pacotes maliciosos | ✅ | Lockfile sem as versões comprometidas listadas (ChainDrop, `crypt-validater`, `pyxcp` etc.); `pip install` só do PyPI com versão pinada; Socket Firewall no CI |
| A37 Gate de regressão de RLS | N/A | Sem Supabase |
| A38 Ferramentas de acesso remoto | N/A | Estação de trabalho do operador — fora do escopo do repo (verificação do ambiente, cron diário) |
| A39 Console silencioso | ✅ | Verificado com leitura REAL do console (Playwright headless, 0 mensagens) local e no CI |
| A40 Contas do operador (passkey) | N/A | Conta do operador — fora do escopo do repo |
| A41 SO e bibliotecas do sistema | N/A | Estação/VM do operador — fora do escopo do repo (a VM local está com glibc/Node/Brotli abaixo do patch — registrado na varredura de 10/12, sem aplicação automática) |
| A42 TruffleHog com verificação de validade | ✅ | Workflow `secret-scan.yml` (`--results=verified,unknown`, sem `--verify` — é o padrão do TruffleHog v3), semanal + push/PR |
| A43 ZAP DAST | ✅ | Workflow `zap.yml` contra o Pages; gate falha só em HIGH |
| A44 Private vulnerability reporting | ✅ | Habilitado na configuração do repo (verificado por API após o push) |
| A45 Pre-commit com Gitleaks | ✅ | `.pre-commit-config.yaml` (gitleaks v8.30.1) + workflow `pre-commit.yml` |
| A46 Fuzzing | ✅ | Atheris em `fuzz/fuzz_validate.py` (validador + sanitização), job `fuzz.yml` com 5000 runs |
| A47 Socket.dev | ✅ | Workflow `socket.yml` (firewall-free, `sfw pip install -r requirements.txt`) |
| A48 Modelos de ML em formato seguro | N/A | Não há modelo de ML neste projeto |
| A49 Canary tokens | ✅ PLANTADA 11/12 | URL: https://canarytokens.com/feedback/tags/s7nvmww8j731el6wr3ghhqb46/post.jsp — alerta para victorduarterabelo@gmail.com. Tipo URL (nunca credencial). |
| A50 security.txt | ✅ | `docs/.well-known/security.txt` (RFC 9116) com contato e prazo |
| A51 Config do Gitleaks não anula detecção | ✅ | `.gitleaks.toml` com `[extend] useDefault = true` + passo de validação (trava) no job `gitleaks` do CI |

### Controles MCP (M1–M7)

| Item | Status | Evidência |
|---|---|---|
| M1 Validação de entrada em cada tool | ✅ | Pydantic por tool; testes |
| M2 Rate limiting por tool | ✅ | 120/min por tool; teste de estouro |
| M3 Teto de resposta | ✅ | 1 MB; teste de corte |
| M4 Sanitização contra prompt injection | ✅ | Marcador de DADO + citação de linhas de instrução; teste adversário |
| M5 CORS restrito + security headers | ✅ | HTTP/SSE só em localhost; CSP na demo; sem CORS aberto |
| M6 Sem dado de usuário sem B2/B7 | ✅ | Não há dado de usuário; seção 2 N/A |
| M7 OAuth sem registro aberto | N/A | Sem OAuth neste servidor (só dado público) |

### Seção 3 — site estático

A demo no Pages é estática, sem dado de usuário: A7 com compensação (CSP via meta + frame-buster), A39 verificado, sem dependência externa (nada de SRI a aplicar — não há script/style externo), sem analytics.

## 5. Riscos aceitos (com gatilho de revisita)

| Risco | Por que é aceitável agora | Gatilho de revisita |
|---|---|---|
| Snapshot curado (não em tempo real) | A ANPD não tem API pública; o snapshot versionado e datado é o desenho honesto | Quando a ANPD publicar API ou feed oficial |
| Percentual-base da dosimetria é de referência, não a tabela oficial | Declarado na resposta; a tabela oficial está no Anexo da Res. 4/2023 | Quando a CP 03/2026 virar resolução (a régua muda) |
| Prazos do art. 48 só com feriados nacionais | Documentado na resposta; feriados locais variam por município | Se houver demanda por calendário por UF |
| A49 canary URL | ✅ Plantada 11/12 — https://canarytokens.com/feedback/tags/s7nvmww8j731el6wr3ghhqb46/post.jsp | Alerta para victorduarterabelo@gmail.com |

## 6. Auditoria

- Pré-publicação (11/12/2026): 47 testes passando, CI verde, console 0 mensagens, baseline item a item acima.
- Teste adversário: `tests/test_adversarial.py` (11 vetores de injeção + validação do snapshot).
- Próxima auditoria completa: mensal, contra a baseline vigente.

## Auditoria 12/12 (passadas 3/4)
Sanitização M4 recursiva (listas/dicts aninhados e `info()`), com remoção de zero-width/bidi na cópia de detecção; feriados nacionais calculados por ano (fixos + móveis via Páscoa/Computus), sem erro de prazo fora de 2026–2027; teto M3 vale para a resposta final com cabeçalho e sufixo; validação do snapshot reporta registro não-dict/data inexistente/tipos errados sem quebrar; rate limiter com poda e teto de chaves.

## Cobertura por catálogo de ameaças (A57–A64) — 13/12/2026

Fechamento da auditoria integral: cobertura declarada **por catálogo e por
superfície**, nunca absoluta. Catálogos: OWASP Top10 2025/ASVS 5/API 2023/
LLM+Agentic 2026/MCP, MITRE ATT&CK/ATLAS, CWE Top25 2025, NIST CSF2/SSDF/
AI RMF, CIS v8.1, CISA KEV, STRIDE/LINDDUN, SLSA v1.2, LGPD/ANPD.
Superfície deste repo: mcp, web.
Nível ASVS (A58): L2 (login/dados ou MCP/IA). Achado mapeia ASVS+OWASP+CWE.
Evidência automatizada presente: Gitleaks+TruffleHog `--results=verified,unknown` (action injeta `--fail`; repetir a flag quebra o CLI — provado em log 13/12); SBOM CycloneDX em CI; ZAP baseline agendado; fuzz em CI; uptime horário Pages (A28); console silencioso A39 em CI.
KEV∩inventário (A60): catálogo CISA KEV 2026.12.11 (11/12/2026) × alertas
Dependabot abertos = **0 matches** em 13/12/2026 (alertas abertos: 0).
SLSA (A61): sem release pública binária: N/A registrado (A61); SBOM em CI cobre o inventário. LLM/agente (A59): MCP/IA presente: conteúdo lido é entrada não confiável, allowlist de tools, log de tool-call, eval adversarial nos testes do repo (A59); promptfoo/garak/PyRIT ficam como camada de release.
Humano (A63): callback em número conhecido + dupla aprovação para mudança
sensível; voz/vídeo/rosto não autenticam. Resposta (A64): plano em
`INCIDENT-RESPONSE.md`; tabletop simulado registrado em 13/12/2026,
próximo trimestral até 2027-03-13; restore drill onde houver dados
persistentes (ver exceções/gatilhos neste documento, se houver).
Toda vulnerabilidade, ainda que improvável, entra na matriz ou é N/A por
superfície inexistente — probabilidade baixa nunca exclui ameaça.

| # | Ameaça (catálogo) | Aplicação | Prevenção/detecção/teste/evidência ou motivo do N/A |
|---|---|---|---|
| 1 | Broken Access Control/IDOR/BOLA | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 2 | Misconfiguration/headers/CSP | aplicável | controles da baseline + evidência em CI (ver acima) |
| 3 | Supply chain/pacote malicioso | aplicável | controles da baseline + evidência em CI (ver acima) |
| 4 | Injection | aplicável | controles da baseline + evidência em CI (ver acima) |
| 5 | XSS | aplicável | controles da baseline + evidência em CI (ver acima) |
| 6 | SSRF | aplicável | controles da baseline + evidência em CI (ver acima) |
| 7 | Auth quebrada/credential stuffing | N/A | superfície inexistente neste repo (auth) — nunca por improbabilidade |
| 8 | Phishing/deepfake IA (humano) | aplicável | controles da baseline + evidência em CI (ver acima) |
| 9 | Segredo vazado | aplicável | controles da baseline + evidência em CI (ver acima) |
| 10 | Crypto fraca/JWT | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 11 | Desserialização/upload/path traversal | aplicável | controles da baseline + evidência em CI (ver acima) |
| 12 | XXE/zip-slip | N/A | superfície inexistente neste repo (backend/desktop) — nunca por improbabilidade |
| 13 | Rate limit/custo/DoS | aplicável | controles da baseline + evidência em CI (ver acima) |
| 14 | Prompt injection | aplicável | controles da baseline + evidência em CI (ver acima) |
| 15 | Excessive agency/tool misuse MCP | aplicável | controles da baseline + evidência em CI (ver acima) |
| 16 | Tool poisoning/memória/RAG | aplicável | controles da baseline + evidência em CI (ver acima) |
| 17 | Vazamento prompt/PII em LLM | aplicável | controles da baseline + evidência em CI (ver acima) |
| 18 | Modelo ML malicioso/pickle | N/A | superfície inexistente neste repo (ia/ml) — nunca por improbabilidade |
| 19 | CI/CD poisoning/PPE | aplicável | controles da baseline + evidência em CI (ver acima) |
| 20 | Conta bot/GitHub roubada | aplicável | controles da baseline + evidência em CI (ver acima) |
| 21 | KEV sem patch | aplicável | controles da baseline + evidência em CI (ver acima) |
| 22 | Container/K8s privilegiado | N/A | superfície inexistente neste repo (docker/k8s) — nunca por improbabilidade |
| 23 | Cloud IAM/rede exposta | N/A | superfície inexistente neste repo (cloud/k8s) — nunca por improbabilidade |
| 24 | IoT credencial/OTA/debug | N/A | superfície inexistente neste repo (iot) — nunca por improbabilidade |
| 25 | Mobile storage/pinning | N/A | superfície inexistente neste repo (mobile) — nunca por improbabilidade |
| 26 | Desktop auto-update/segredo binário | N/A | superfície inexistente neste repo (desktop) — nunca por improbabilidade |
| 27 | Insider/offboarding | aplicável | controles da baseline + evidência em CI (ver acima) |
| 28 | Físico: tela/dispositivo | aplicável | controles da baseline + evidência em CI (ver acima) |
| 29 | Privacidade/LGPD/RIPD | N/A | superfície inexistente neste repo (auth/backend/dados) — nunca por improbabilidade |
| 30 | Webhook replay/pagamento | N/A | superfície inexistente neste repo (pagamento) — nunca por improbabilidade |
| 31 | Race/TOCTOU | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 32 | DNS takeover/email spoof | aplicável | controles da baseline + evidência em CI (ver acima) |
| 33 | Localhost/dev server exposto | aplicável | controles da baseline + evidência em CI (ver acima) |
| 34 | Extensão editor/navegador maliciosa | aplicável | controles da baseline + evidência em CI (ver acima) |
| 35 | Malware que chama LLM/agente atacante | aplicável | controles da baseline + evidência em CI (ver acima) |
| 36 | Data poisoning/backdoor | N/A | superfície inexistente neste repo (ia/ml) — nunca por improbabilidade |
| 37 | Roubo de modelo/inferência | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 38 | Backup/ransomware/restore | N/A | superfície inexistente neste repo (backend/dados) — nunca por improbabilidade |
| 39 | Log forjado/ausente | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 40 | Licença/acessibilidade/performance | aplicável | controles da baseline + evidência em CI (ver acima) |
