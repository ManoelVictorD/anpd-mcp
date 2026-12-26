# SLO e recuperação — anpd-mcp — Dados vivos e versionados da ANPD para agentes de IA

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Quando chamar uma pessoa (ESP-20, 2026-12-26)

O alerta que acorda gente é o snapshot da ANPD vencido ou a demonstração
fora do ar: agente de IA aconselhando com regra velha é impacto iminente
sobre quem pergunta, e a ação é direta, rodar a atualização, conferir o
diff dos registros e republicar. Urgência sem ação não chama: variação
de contagem de registros dentro do esperado, consulta pública ainda em
andamento e falha transitória de rede na coleta ficam registradas para a
revisão seguinte, sem interromper ninguém. Se a coleta falhar duas
janelas seguidas, o caso muda de classe e passa a chamar, porque o dado
velho vira a resposta padrão.
