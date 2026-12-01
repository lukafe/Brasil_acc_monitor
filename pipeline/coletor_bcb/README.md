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

**Caminho principal — dentro do Postgres (ativo desde 30/11/2026):**
`capture.sql` cria `brasil_monitor.capture_bcb_snapshot()`, que usa a extensão `http` do Supabase para buscar os dois endpoints, normaliza e grava em `bcb_snapshots` + um registro em `runs` (`run_type = 'bcb_snapshot'`). Agendado no `pg_cron` (`brasil-monitor-bcb-snapshot`, `0 9 * * *` = 06:00 BRT). Primeiro snapshot: 30/11/2026 (120 pedidos + 24 autorizadas).

**Views para o pipeline:** `v_bcb_diff` (mudanças entre os dois últimos dias), `v_bcb_placar` (totais), `v_bcb_ausentes` (empresas da planilha fora das listas do BCB).

**Correspondência BCB ↔ planilha:** `bcb_company_map` (raiz do CNPJ → empresa). Em 30/11: 119 por CNPJ, 21 por nome exato (planilha sem CNPJ), 2 manuais de confiança média (Foxbit OTC e Núclea, CNPJ da planilha diferente do BCB), 2 fora da planilha (Higherway — indeferido; OZ Sociedade CC — autorizada IN 701). **Braza Bank** está na planilha como IN 701 mas não aparece na lista oficial de autorizadas.

**Edge Function (`edge_function.ts`):** alternativa não implantada, mantida como reserva.

**Caminho reserva — tarefa agendada:** WebFetch nos dois endpoints pedindo todos os registros literalmente + `normalize.py`, conferindo totais.

## Checagens de saúde (o resumo diário precisa mostrar quando falham)

- Falha de rede/HTTP ≠ "sem mudanças". Se qualquer endpoint falhar, o run fica `erro` e a mensagem do dia mostra `⚠️ BCB não lido hoje`.
- Queda de mais de 10% no total de uma lista de um dia para o outro → tratar como suspeita (provável erro da fonte), não publicar como "removidas" sem confirmar no dia seguinte.
- Caminho reserva: a soma das contagens por fase precisa bater com o total; se não bater, refazer a leitura.

## Necessidades de schema (para o chat dos dossiês, dono de `db/`)

`brasil_monitor.bcb_snapshots` precisa, além do que já está no prompt dos dossiês:
- `source_list text` — `'pedido_spsav'` | `'autorizada'`
- `cnpj_root text` — 8 dígitos normalizados (chave de casamento)
- unique passa a ser `(snapshot_date, source_list, cnpj_root, modality)`

## Monitor de processos (subfases) — ligado em 01/12/2026

Segunda fonte, já existente no mesmo projeto: schema `bcb_monitor` (API Olinda `Processos_Autorizacao`, pg_cron `bcb-monitor-psav-diario`, 05:47 BRT desde 01/12 — antes era 08:47). Tem o **número PE** e a **situação** de cada processo (`Em Agenda`, `Em Exame`…). Em 01/12: 120 pedidos de SPSAV, os mesmos 120 da lista do site; 119 casados com o universo.
- `brasil_monitor.v_bcb_processos` — processo → empresa (via `bcb_company_map`), com `status_bcb` normalizado (`situacao_to_status`).
- `brasil_monitor.v_bcb_eventos_pendentes` — eventos ainda não publicados pelo Radar.
- `brasil_monitor.sync_status_from_monitor()` — grava `status_bcb` e `processo_bcb` nos dossiês (fonte nível A). Primeira execução: 119 empresas, 51 status corrigidos.
- O Radar é o dono de `bcb_monitor.eventos.notificado_em`. A tarefa antiga "Monitor BCB – pedidos de PSAV" (DM + notas no HubSpot) segue **desativada** — não religar, para não duplicar alertas. Backlog anterior a 27/11 foi marcado como notificado em 01/12.

## Lacunas conhecidas

- ~~Histórico fino do processo~~ → resolvido pelo monitor de processos (acima). A API Olinda tem data-base mensal, mas a situação muda dentro do mês (ex.: 30/11, Coinbase Brasil e Bitcoin P2P: Em Agenda → Em Exame).
- **Empresas que estavam na lista e somem:** podem ser desistência, autorização ou erro da fonte — o diff marca, o avaliador confirma em outras fontes.
