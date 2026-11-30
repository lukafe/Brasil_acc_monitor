# Coletor BCB

Lê todo dia as duas listas oficiais do Banco Central sobre ativos virtuais, salva o retrato do dia e detecta o que mudou em relação ao dia anterior. **Não usa LLM**: comparação de status é feita por código.

## Fontes (descobertas em 30/11/2026)

| Lista | Endpoint | Campos | Total em 30/11 |
|---|---|---|---|
| Pedidos de autorização de SPSAV (IN 704) | `GET https://www.bcb.gov.br/api/servico/sitebcb/SPSVAs_autorizacao` | `CNPJ`, `Title`, `Modalidade`, `Fase` | 120 (119 Em exame, 1 Indeferido) |
| Instituições já autorizadas que podem atuar com ativos virtuais (IN 701) | `GET https://www.bcb.gov.br/api/servico/sitebcb/ifs-autorizadas-ativos-virtuais` | `CNPJ`, `Title`, `TipoAtuacao` | 24 |

- Sem parâmetros, sem token, sem paginação. Resposta: `{"conteudo": [...]}`.
- Página humana correspondente: `https://www.bcb.gov.br/estabilidadefinanceira/autorizabc?modalAberto=spsavs-pedido-fase`.
- Endpoints de apoio (não trazem dados): `cabecalhotabela`, `configtabela`, `modaldados`.

### Peculiaridades que a normalização trata

1. **CNPJ só com a raiz (8 dígitos).** Lista 1 vem com pontos (`"66.643.089"`); lista 2 vem sem formato e às vezes sem zero à esquerda (`"4062902"` → `04062902`). O Banco do Brasil aparece como `"00000000"`, que é a raiz correta do CNPJ dele (00.000.000/0001-91).
   → O casamento com a Main List é feito pelos **8 primeiros dígitos** do CNPJ da planilha.
2. **HTML no nome** (ex.: `"Brasil 8 Sociedade ... <br>Ltda."`) → tags removidas.
3. **Sem datas nem histórico.** A lista não diz *quando* a fase mudou; a data da mudança é inferida pelo primeiro snapshot em que ela aparece.
4. **Fases granulares não aparecem.** A lista só mostra "Em exame" / "Indeferido" (e, presumivelmente, "Autorizado" no futuro). Situações intermediárias (ex.: "Em agenda", "Aguardando manifestação do titular") só existem na consulta por número de processo (PE), que as listas não trazem. Ver "Lacunas".

## Como roda

**Caminho principal — Supabase (determinístico):**
`edge_function.ts` é uma Edge Function (`bcb-snapshot`) que busca os dois endpoints, normaliza e grava em `brasil_monitor.bcb_snapshots`, mais um registro em `brasil_monitor.runs`. Agendada por `pg_cron` às 06:00 BRT (09:00 UTC). Guarda o JSON bruto em `raw`.

**Caminho reserva — tarefa agendada do Claude:**
se a Edge Function falhar, a tarefa diária usa WebFetch nos dois endpoints pedindo todos os registros literalmente, roda `normalize.py` e confere os totais (ver "Checagens").

**Diff:** `normalize.diff(anterior, atual)` devolve:
- `novas` — empresa que entrou numa lista (pedido novo ou nova autorizada)
- `removidas` — empresa que saiu de uma lista (ex.: saiu dos pedidos porque foi autorizada → aparece em `novas` da outra lista no mesmo dia)
- `mudou_fase` — mesma empresa/modalidade com fase diferente (ex.: Em exame → Indeferido)
- `mudou_modalidade`

## Checagens de saúde (o resumo diário precisa mostrar quando falham)

- Falha de rede/HTTP ≠ "sem mudanças". Se qualquer endpoint falhar, o run fica `erro` e a mensagem do dia mostra `⚠️ BCB não lido hoje`.
- Queda de mais de 10% no total de uma lista de um dia para o outro → tratar como suspeita (provável erro da fonte), não publicar como "removidas" sem confirmar no dia seguinte.
- Caminho reserva: a soma das contagens por fase precisa bater com o total; se não bater, refazer a leitura.

## Necessidades de schema (para o chat dos dossiês, dono de `db/`)

`brasil_monitor.bcb_snapshots` precisa, além do que já está no prompt dos dossiês:
- `source_list text` — `'pedido_spsav'` | `'autorizada'`
- `cnpj_root text` — 8 dígitos normalizados (chave de casamento)
- unique passa a ser `(snapshot_date, source_list, cnpj_root, modality)`

## Lacunas conhecidas

- **Histórico fino do processo:** só via "Consultar situação de processo de autorização" com o Número PE. Próximo passo: descobrir se os números PE aparecem em comunicados do BCB no DOU ou na imprensa, e guardar por empresa no dossiê.
- **Empresas que estavam na lista e somem:** podem ser desistência, autorização ou erro da fonte — o diff marca, o avaliador confirma em outras fontes.
