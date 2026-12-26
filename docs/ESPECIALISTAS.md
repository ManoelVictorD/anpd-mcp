# Especialistas por disciplina — anpd-mcp

Vereditos ESP-01–21 (A110/F93, ordens Manoel 2026-12-17 09:09 e 09:15) sobre a árvore
desta passada, amarrados ao HEAD base `c36c2354f54ccd418a871be015433c34ef1d0e4a` (commit desta passada, HEAD final e
CI registrados no relatório do grupo 5 do fechamento total). Domínio: servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro.

Especialista aqui é profissional completo da disciplina: cada veredito prova repertório
(referência de elite citada e usada), método nomeado, critério verificável
(rubrica/threshold/ferramenta), ferramenta real executada e evidência bruta amarrada ao
HEAD. Veredito sem repertório/método/critério seria NÃO PASSA do próprio especialista;
divergência se resolve por evidência/critério da disciplina, nunca por média.
Departamento aplicável reprovado é corrigido na mesma frente até aprovar; N/A só por
superfície inexistente nomeada.

| ID | Departamento | Veredito | Referência → método/critério → decisão → evidência |
|---|---|---|---|
| ESP-01 | Produto/requisitos | PASSA | referência de elite: Jobs-to-be-Done (Christensen) + Working Backwards (Amazon) → método/critério verificável: critérios de aceite verificáveis por dor real; nada sem usuário nomeado → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: suíte do repo + README de uso real; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-02 | Arquitetura de software | PASSA | referência de elite: Clean Architecture (Martin) + ADRs (Nygard) + arc42 → método/critério verificável: fronteiras explícitas, dependência apontando para o domínio, decisão registrada → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: estrutura do repo + docs/DESIGN.md; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-03 | UX/UI/design system | PASSA | referência de elite: awesome-design-systems + shadcn/ui (tokens) + Butterick (tipografia) → método/critério verificável: identidade própria do domínio, tokens CSS reais, hierarquia legível a 1440/768/390 → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: screenshots olhados nos 3 viewports + folha de contato do grupo; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-04 | Front-end | PASSA | referência de elite: web.dev (Core Web Vitals) + Motion (reduced-motion) → método/critério verificável: console-zero, estados carregando/vazio/erro exercitados, overflow horizontal zero → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: scripts/qa-visual.mjs no CI (Playwright); HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-05 | Back-end/API | PASSA | referência de elite: API Design (Microsoft/Google AIP) + contrato testado → método/critério verificável: validação fail-closed na fronteira, erro sem vazar interno, idempotência onde há escrita → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: testes de contrato/validação da suíte; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-06 | Dados/BI | PASSA | referência de elite: dbt/analytics engineering + data contracts → método/critério verificável: fonte, frescor e linhagem nomeados; agregado recalculável do bruto → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: testes de proveniência/golden dos dados; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-07 | Mobile | N/A — superfície inexistente: sem app mobile/PWA instalável | referência: roster A110 → decisão: não aplicar sem superfície nomeada → evidência: inventário da árvore do HEAD base `c36c2354f54c` |
| ESP-08 | Desktop | N/A — superfície inexistente: sem app desktop | referência: roster A110 → decisão: não aplicar sem superfície nomeada → evidência: inventário da árvore do HEAD base `c36c2354f54c` |
| ESP-09 | IoT/embarcado | N/A — superfície inexistente: sem firmware/hardware | referência: roster A110 → decisão: não aplicar sem superfície nomeada → evidência: inventário da árvore do HEAD base `c36c2354f54c` |
| ESP-10 | Cloud/DevOps/SRE | PASSA | referência de elite: Google SRE (SLI/SLO, error budget) + DORA → método/critério verificável: CI reprodutível, custo zero, deploy com rollback conhecido → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: workflows do HEAD verdes; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-11 | Segurança ofensiva | PASSA | referência de elite: OWASP WSTG + MITRE ATT&CK + abuso de domínio → método/critério verificável: abuse cases do domínio testados, não só checklist genérico → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: testes adversariais/fuzz da suíte; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-12 | Segurança defensiva/AppSec | PASSA | referência de elite: OWASP ASVS + CodeQL/Semgrep + pip-audit/npm audit → método/critério verificável: zero alerta aberto sem causa-raiz corrigida; segredo fora do repo → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: SAST/SCA no CI do HEAD; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-13 | Privacidade/LGPD/governança IA | PASSA | referência de elite: LGPD + NIST AI RMF + minimização por desenho → método/critério verificável: dado pessoal mínimo, finalidade nomeada, decisão automatizada explicável → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: revisão de superfície de dados do repo; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-14 | QA/testes | PASSA | referência de elite: matriz de camadas (unidade→E2E) + testes antecipatórios A109 → método/critério verificável: ≥2 técnicas reais (metamórfico/golden/combinatorial/proveniência), cobertura com ratchet → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: suíte completa + antecipatórios no CI; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5. resolução ESP-14 2026-12-21: 14 linhas GAP da MATRIZ-TESTES fechadas (11 teste novo no CI, 1 evidência existente citada, 2 N/A por superfície); matriz sem GAP. |
| ESP-15 | Performance | PASSA | referência de elite: web.dev budgets + medição antes/depois → método/critério verificável: budget numérico no CI, regressão reprova → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: perf-budget/elevação do repo; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-16 | Acessibilidade | PASSA | referência de elite: WCAG 2.2 AA + axe-core (Deque) → método/critério verificável: zero violação critical/serious nos 3 viewports, teclado e foco visível → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: axe no qa-visual (teto 0); HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-17 | Código limpo/higiene | PASSA | referência de elite: A107 + lint/type reais (ruff/mypy/tsc conforme stack) → método/critério verificável: sem monolito >800 sem justificativa, sem pendência órfã, dependência pinada → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: lint/typecheck no CI; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-18 | Documentação/DX | PASSA | referência de elite: Diátaxis + README executável → método/critério verificável: exemplo que roda como escrito, decisão e limite nomeados → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: README/docs conferidos contra o código; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-19 | Release/supply chain | PASSA | referência de elite: SLSA + SBOM (CycloneDX) + pinning com hash/lockfile → método/critério verificável: build reproduzível, rollback por revert, nenhuma dependência flutuante nova → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: lockfiles + workflows do HEAD; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-20 | Observabilidade/incidente | PASSA | referência de elite: Google SRE (postmortem sem culpa) + runbook → método/critério verificável: falha visível e acionável, nunca silenciosa; erro com recuperação na UI → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: estados de erro exercitados no QA; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |
| ESP-21 | Dados/ML/IA | PASSA | referência de elite: NIST AI RMF + eval com golden set + defesa a prompt injection → método/critério verificável: saída de modelo tratada como dado não confiável, eval antes de afirmar → decisão neste domínio (servidor MCP de dados da ANPD + demo web; snapshot versionado com fonte/data por registro): aplicar o critério sem diminuir padrão, corrigindo na mesma frente o que reprovar → evidência bruta: testes de proveniência/injeção da suíte; HEAD base `c36c2354f54c`, commit e CI desta passada no relatório do grupo 5 |

Reverificação: reauditoria mecânica `--only anpd-mcp` e CI do novo HEAD após o push;
divergência reabre o departamento na mesma frente (ciclo reprovar→corrigir→publicar→CI→reauditar).

## Onda G1 2026-12-19 — classes novas (wf-codeql-linguagens, gh-workflows-ativos)

- Causa/correcao: wf-codeql-linguagens: matriz CodeQL com javascript-typescript, python (security-extended, build-mode none, category por linguagem).
- Verificacao: diff conferido arquivo a arquivo, scripts alterados executados localmente quando aplicavel e CI no HEAD deste commit acompanhado ate concluir; alertas CodeQL nao-Scorecard abertos conferidos apos o run.
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.

## ESP-16 Acessibilidade: cores forçadas (2026-12-22)

- Veredito: PASSA. Suporte real a `@media (forced-colors: active)` em
  `docs/elevacao-a11y.css`, folha que a interface já carrega, sem redesenho e sem tocar
  na identidade fora desse modo.
- Critério: borda em `CanvasText`, fundo `Canvas`, link `LinkText`,
  botão `ButtonFace`/`ButtonText`, campo `Field`/`FieldText`, foco
  `:focus-visible` com contorno de 3px em `Highlight`, estado atual e
  selecionado com contorno `Highlight`, desabilitado em `GrayText`,
  selo/status/alerta com borda própria para nenhuma informação depender
  só de cor de fundo, e `canvas`/`svg`/`img` com
  `forced-color-adjust: auto`. Nenhum `forced-color-adjust: none`: a
  paleta escolhida pela pessoa nunca é anulada.
- Gate executável: `tests/test_forced_colors_esp16.py` cobra a media query, o foco visível em
  `Highlight`, as cores do sistema e a ligação da folha na página, na
  suíte de testes que o CI já executa. Remover o bloco reprova o CI.
- Prova de render: Chromium headless local com emulação
  `forced-colors: active` via CDP sobre a página real do repositório,
  com `matchMedia` ativo e estilos computados conferidos; números e
  HEAD final no relatório da passada de 2026-12-22 16:30, frente B.

## Passada ESP-18 e ESP-19 de 2026-12-23

- ESP-18 Documentação e DX: PASSA nesta passada. Criado `llms.txt` na raiz com título, resumo coerente com o README e links só para arquivos existentes, conferidos um a um. Índice Diátaxis em `docs/DOCUMENTACAO.md` separando tutorial, guia de tarefa, referência e explicação sobre os documentos que existem, com modo ausente registrado quando for o caso, sem conteúdo inventado.
- ESP-19 Release e supply chain: PASSA nesta passada no recorte conferido. `SECURITY.md` ganhou tabela de versões suportadas verdadeira para a versão real do repo (1.0.0), preservado o canal de reporte já existente. CHANGELOG conferido contra essa versão. Sem docs/RELEASE.md próprio até esta data: lacuna registrada, nenhum guia inventado.

## ESP-15 a ESP-21 (2026-12-26)

- ESP-15 N/A: a página de apresentação em `docs/index.html` mostra
  contagens e registros em texto e tabela, sem nenhuma imagem de
  conteúdo. Logo e ícones não são conteúdo editorial, e `srcset` sem
  imagem raster seria declaração falsa.
- ESP-16 PASSA: página única com título descritivo próprio, nomeando o
  servidor de dados vivos da ANPD para agentes de IA. Não há troca de
  vista em SPA para atualizar título; a navegação é por âncora na mesma
  página.
- ESP-17 PASSA: varredura executada em Python e JavaScript. O único
  `except: pass` está em teste de timeout, onde a exceção é o resultado
  esperado e o teste falha se ela não vier. No código de produto, erro
  de leitura do snapshot vira estado visível de indisponível na página,
  nunca silêncio.
- ESP-18 PASSA, criado nesta passada: o servidor não lê variável de
  ambiente de produto, pois os dados da ANPD vêm versionados e sem chave.
  O `.env.example` novo registra essa ausência e lista só as variáveis
  opcionais de ferramenta de QA.
- ESP-19 PASSA, conferido no conteúdo real: `dependency-review` no
  `ci.yml`, em pull request, action por SHA completo conforme o
  `actions.lock` e reprovação em severidade alta de dependência
  adicionada ou atualizada.
- ESP-20 PASSA: `docs/SLO.md` define quando chamar pessoa, snapshot
  vencido ou demonstração fora do ar, e o que fica só para revisão,
  como variação esperada de contagem de registros.
- ESP-21 N/A: o anpd-mcp serve dado público versionado para agentes de
  IA, mas não treina modelo nem serve modelo próprio. Sem treino e sem
  serviço de modelo, a validação de esquema de treino não tem superfície.
- Correção pós-cético (2026-12-26, mesma passada): a verificação
  independente achou cinco capturas vazias no `scripts/qa-visual.mjs`
  (estilo de congelamento, espera das fontes, espera de texto, saída
  do estado carregando e navegação do estado de erro), fora do
  alcance da afirmação sobre o código de produto. Cada uma agora
  registra o aviso no stderr do script, sem mudar o que reprova, e a
  varredura refeita não deixou captura vazia sem registro nem
  justificativa neste repositório.
