# Dados da ANPD — snapshot versionado

O diretório `data/` é o coração do **anpd-mcp**: um snapshot curado dos
dados públicos da ANPD, com **fonte, data e versão em cada registro**.

## Arquivos

- `snapshot.json` — os registros (sanções, dosimetria, consultas públicas,
  guias, estatísticas, temas prioritários e normas). Formato
  `anpd-mcp-snapshot/1`.
- `snapshot.meta.json` — metadados da versão: data de geração, total de
  registros por tipo, lista de fontes e o **diff contra a versão anterior**
  (adicionados / alterados / removidos).

## Versionamento

- A versão é a data de geração no formato `AAAA.MM.DD`
  (ex.: `2026.12.11`).
- Toda atualização gera uma nova versão com o diff completo — nada é
  sobrescrito em silêncio. Um agente que consome o servidor sabe exatamente
  o que mudou desde a última versão que viu.
- Registros com data conhecida só até o mês trazem `"data_aproximada": true`
  e a data é o dia 1º do mês — nunca inventamos o dia exato.

## Atualização

1. Edite `snapshot.json` (ou gere um novo a partir das fontes públicas com
   `scripts/update_snapshot.py --help`).
2. Rode `python scripts/check_data.py` — valida esquema, fontes, datas e
   coerência do diff; falha se qualquer registro estiver sem fonte, sem
   data ou sem versão.
3. Atualize `snapshot.meta.json` com a nova versão e o diff.
4. Rode `python scripts/sync_demo_data.py` para copiar o snapshot para a
   demo do Pages (`docs/data/snapshot.json`).

## O que o snapshot NÃO é

- Não é parecer jurídico nem consultoria: os valores de dosimetria são
  **estimativas educativas** a partir do regulamento vigente, e toda
  resposta do servidor traz esse aviso.
- Não é dado em tempo real: é um snapshot curado, versionado e datado.
  A data de cada registro está no próprio registro — o agente sabe se o
  dado é de ontem ou de 2023.
