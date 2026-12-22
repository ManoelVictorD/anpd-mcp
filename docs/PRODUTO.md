# Produto - anpd-mcp - Dados vivos e versionados da ANPD para agentes de IA



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## Árvore de oportunidade e solução (OST)

Método de Teresa Torres (Product Talk), baseline A131, registrado em
2026-12-22 na passada ESP-01. Este documento ainda não nomeava North
Star; ela fica registrada aqui a partir da métrica de sucesso já
declarada e da dor do README, como definição registrada e sem
telemetria: consultas do agente respondidas a partir do snapshot
versionado, com fonte, data e versão citadas na resposta. Resultado
buscado: o agente que aconselha sobre LGPD sabe da sanção recente, da
consulta pública que muda a dosimetria e do que mudou desde a última
versão que ele viu, sem inventar dia exato nem origem.

Oportunidades do cliente, derivadas da dor documentada:

1. O agente responde com regra velha porque não alcança os dados
   vivos da ANPD: sanções, consultas públicas, guias e incidentes.
2. Sem versão e sem diff, o agente não sabe o que mudou e repete a
   resposta antiga com confiança nova.
3. Data conhecida só até o mês vira dia inventado, e estimativa de
   dosimetria é lida como parecer jurídico.

Soluções comparadas para a oportunidade principal (a primeira):

| Solução | Como atacaria | Decisão e motivo |
|---|---|---|
| Servidor MCP somente leitura com snapshot versionado da ANPD, cada registro com fonte, data e diff (adotada) | 9 ferramentas de consulta sobre decisões, dosimetria, consultas, guias, incidentes, prazos e temas prioritários | Adotada: entrega o dado vivo com procedência onde o agente já trabalha, sem auditar política nem escrever nada |
| Auditoria de política de privacidade como os MCP de LGPD existentes | Analisar o texto da política contra a lei | Descartada: lgpd-mcp e vizinhos já fazem isso; o buraco aqui é o dado vivo da ANPD, não outra auditoria |
| Serviço hospedado com conta e busca em tempo real no site da ANPD | Raspar gov.br/anpd a cada consulta e responder o mais novo | Adiada: sem snapshot versionado não há diff nem reprodutibilidade, e conta com chave cria custo e superfície que o uso local não pede |

Teste de suposição antes da próxima evolução: a suposição mais
arriscada é que o agente consulta anpd_snapshot_info antes de
responder quando a ferramenta recomenda isso. Antes de adicionar
fonte nova, testar com perguntas sobre a multa recente e a CP
03/2026 em sessões acompanhadas com o playground. Limiar declarado
como hipótese, antes do teste: pelo menos 8 de 10 respostas citam
fonte, data e versão do snapshot sem serem pedidas. Abaixo disso,
corrige-se a descrição das ferramentas antes de ampliar a base.

## Classificação de Kano das funcionalidades

Método de Kano e outros (1984), baseline A158. Origem desta
classificação: hipótese registrada com evidência do README e do
código, sem amostra de usuários; nenhum coeficiente de satisfação ou
de insatisfação é afirmado, e coeficientes só entram quando houver
amostra com o par de perguntas funcional e disfuncional. Regra de
decisão: funcionalidade obrigatória incompleta reprova o lançamento;
indiferente e reversa não entram sem justificativa registrada neste
documento.

| Funcionalidade | Classe | Justificativa |
|---|---|---|
| Fonte oficial, data e versão em cada registro, com data aproximada declarada | Obrigatória | Sem procedência o agente volta a responder de memória, que é a dor |
| Snapshot versionado com diff de adicionados, alterados e removidos | Obrigatória | Saber o que mudou é o diferencial; sem diff é só uma cópia parada |
| Somente leitura: nenhuma ferramenta escreve ou envia dado | Obrigatória | Agente com escrita sobre dado regulatório criaria risco sem ganho |
| Busca textual com filtro por tipo e listagem de sanções com filtros de ano, setor e multa | Desempenho | Quanto mais direto o recorte, menos o agente varre e alucina |
| Prazo de incidente do art. 48 calculado a partir da confirmação | Desempenho | Data certa de comunicação é onde o conselho vira obrigação cumprida |
| Dosimetria como estimativa educativa com fórmula à mostra e aviso de que não é parecer | Atrativa | Mostra a conta sem fingir autoridade jurídica |
| Catálogo com playground de consulta na demonstração | Atrativa | Quem avalia testa as 9 ferramentas antes de instalar |
| Ferramenta de escrita para protocolar comunicação à ANPD pelo agente | Reversa | Quebra o somente leitura e coloca ato jurídico na mão do modelo; fora, sem justificativa que supere esse custo |
| Alerta promocional de curso de LGPD | Indiferente | Não melhora a resposta com dado vivo; fora até haver evidência de demanda |
