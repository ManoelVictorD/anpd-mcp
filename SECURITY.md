# Política de Segurança — anpd-mcp

## Como reportar uma vulnerabilidade

**Não abra uma issue pública** para vulnerabilidades de segurança.

- **Canal preferido:** reporte privado de vulnerabilidades do GitHub (aba *Security* → *Report a vulnerability*) — o reporte privado está habilitado neste repositório.
- **Alternativa:** e-mail para **victorduarterabelo@gmail.com** com o assunto `[anpd-mcp] Vulnerabilidade de segurança`.

Prazo de resposta: até **7 dias** para o primeiro retorno; correção de item crítico em até **24h** após a confirmação.

## O que este projeto faz com dados

- **Não coleta, armazena nem transmite dado pessoal.** O servidor só lê dado público da ANPD (snapshot local, versionado).
- **Não há conta, login, cookie nem analytics.** A demo do Pages não usa analytics e não define cookies.
- **Não há segredo no código.** Nenhuma credencial, token ou chave existe neste repositório — nem para desenvolvimento.
- **Logs:** o servidor não registra conteúdo de chamadas de tools, termos de busca nem dados de quem chama. Em caso de erro, a mensagem é genérica, sem detalhe interno.

## Escopo da análise

Vale reportar: prompt injection via dados do snapshot, bypass de validação de argumentos, bypass do rate limit, vazamento de informação em mensagens de erro, XSS na demo do Pages, dependência vulnerável, e qualquer falha que faça o servidor executar algo que não deveria.

Não vale reportar: o fato de o snapshot ser curado (não em tempo real) — isso é desenho documentado, não falha; nem o fato de o transporte HTTP/SSE não ter autenticação — ele é local por padrão e a documentação exige proxy com autenticação para expor na rede.

## Plano de resposta a incidente (A26)

1. **Quem age:** o mantenedor (Manoel Victor Duarte).
2. **Conter:** se um segredo vazar, ele é rotacionado imediatamente e o histórico é reescrito se necessário; se uma dependência for comprometida, ela é pinada na última versão anterior ao incidente.
3. **Prazo:** item crítico em até 24h; alto em até 7 dias.
4. **Comunicar:** quem reportou é avisado da correção; se houver impacto a usuário, o aviso vai ao README e ao CHANGELOG.
5. **Registrar:** post-mortem curto no THREAT-MODEL.md, com causa, correção e o que mudou na baseline.

## Versões suportadas

| Versão | Suporte |
|---|---|
| 1.0.x (atual: 1.0.0) | Sim, correções de segurança |
| anteriores a 1.0.0 | Não |
