# Banco de dados — `brasil_monitor` (Supabase, projeto GTM-RAISE `eiyjwmckmoyhfidabizu`)

O schema foi criado pelo fluxo de backfill dos dossiês, direto no Supabase. O SQL de cada migração fica guardado no próprio banco:

```sql
select version, name, statements
from supabase_migrations.schema_migrations
where name ilike '%brasil_monitor%' or array_to_string(statements,' ') ilike '%brasil_monitor%'
order by version;
```

| Versão | Migração | O que faz |
|---|---|---|
| 20261130134104 | `001_brasil_monitor` | tabelas, funções `upsert_fact` / `retract_fact` / `end_fact`, views `v_facts_current`, `v_facts_changed`, `v_coverage`, trava de delete |
| 20261130134139 | `002_attribute_vocab` | vocabulário fechado de atributos por camada (89) |
| 20261130134745 | `003_status_bcb_valores_e_staging` | valores granulares de `status_bcb` + staging da planilha |
| 20261130135736 | `bcb_snapshots_source_list_cnpj_root` | colunas `source_list` / `cnpj_root` |
| 20261130135944 | `004_dossier_json` | `dossier_json(company_id)` — dossiê completo em JSON |
| 20261130143603 | `brasil_monitor_bcb_capture` | coletor do BCB no Postgres + `v_bcb_diff`, `v_bcb_placar`, pg_cron (ver `pipeline/coletor_bcb/capture.sql`) |
| 20261130143625 | `brasil_monitor_runs_add_bcb_snapshot_type` | `run_type = 'bcb_snapshot'` |
| 20261130143730 | `brasil_monitor_bcb_company_map` | `bcb_company_map` + `v_bcb_ausentes` |
| (30/11) | `brasil_monitor_dossier_brief` | `dossier_brief(company_id)` — resumo do dossiê |
| (01/12) | `brasil_monitor_link_bcb_monitor` | liga o `bcb_monitor` (processos/subfases): `v_bcb_processos`, `v_bcb_eventos_pendentes`, `sync_status_from_monitor()`, atributo `processo_bcb` |

## Regras do banco (valem para o pipeline)
- **Nada é apagado** (trigger bloqueia delete em `facts`, `sources`, `people`).
- **Fato novo:** sempre via `brasil_monitor.upsert_fact(company_id, layer, attribute, value, confidence, source_id, kind, valid_from, change_note, run_id)`. Ela valida o vocabulário e, se o atributo é de cardinalidade única, encerra o fato anterior (`substituido`, `valid_to`, `superseded_by`).
- **Fato errado:** `retract_fact(fact_id, nota)`.
- **Ler um dossiê:** `select brasil_monitor.dossier_json(company_id)` (completo, 17–39 mil caracteres) ou `brasil_monitor.dossier_brief(company_id)` (resumo, ~1,7 mil — use para listas e para o avaliador) ou `brasil_monitor.dossier_focus(company_id)` (~6 mil — o que o agente de conta precisa no dia).
- **Notícias:** `capture_news(bloco, 24, '3d')` (pg_cron `brasil-monitor-news-b00..b23`, um bloco por minuto, 03:02–03:25 BRT desde 07/12 — antes 06:02–06:25; cada chamada cabe no limite de 2 min do banco) busca no Google News RSS (reserva automática: Bing News RSS) as ~144 empresas + `news_temas`, grava em `news_raw` (dedup por empresa/tema + título + veículo) e registra em `runs` (`news_rss`). Pausa de 1 s entre consultas: rajadas de ~180 seguidas levam 503 do Google, que então fica 2 h pulado (`news_estado`) e a captura cai no Bing News RSS com consulta simples (`"marca" cripto`; o Bing não aceita OR complexo). `news_do_dia(horas, ignorar_vistas)` devolve as matérias que citam a marca/alias (palavra inteira) no título ou resumo, por empresa — inclusive matérias de tema (`via_tema`), menos aliases genéricos de `news_stoplist` — e por tema. "Já visto" só conta fontes de eventos de execuções `diario`.
- **Google News sem desligar à toa (06/12):** antes, a 1ª falha do dia (consulta fria às 06:02) desligava o Google por 2 h e a captura inteira caía no Bing. Agora `fetch_news` tenta de novo, só pausa o Google após 4 falhas seguidas e por 15 min; `news_warmup()` aquece a conexão às 06:01; `capture_news_repescagem(parte)` (06:31/06:33/06:35) tenta o Google de novo para empresas sem resultado Google no dia. Erros reais ficam em `news_http_log`.
- **Não contatar:** `nao_contatar` (Azimut, Safra, Safra DTVM, Genial, Rendimento, Travelex — pedido do Lucas em 03/12) fica fora de `followups_devidos` e `reativacao_candidatas`.
- **Congresso:** `capture_legislativo()` (pg_cron `brasil-monitor-legislativo`, 06:30 BRT) lê a tramitação dos projetos de `leg_proposicoes` (Senado: página oficial da matéria — a API de dados abertos do Senado recusa conexão do banco; Câmara: API de dados abertos) e descobre proposições novas na Câmara por palavra-chave (cripto, ativos virtuais, stablecoin, tokenização…). Grava em `leg_tramitacoes`; `legislativo_do_dia(horas)` entrega o que é novo.
- **Subfases do BCB:** `subfase_glossario` (significado + confiança), `subfase_evidencias` (casos de clientes) e `subfase_contexto(situacao)`. Ver `pipeline/subfases.md`.
- **Follow-ups devidos:** `followups_devidos(dias=14, max=10)` — contas quentes com `em_aberto` e `ultimo_contato` (fato que começa com AAAA-MM-DD) entre 14 e 120 dias, sem oportunidade publicada nos últimos 7 dias.
- **Plano do dia:** `brasil_monitor.plano_do_dia(data, lotes=6, por_grupo=6)` → `totais`, `rotation_slot`, `lotes` e grupos da `varredura`. `brasil_monitor.urls_vistas(text[], dias=7)` diz quais URLs já foram processadas.
- **Hipótese** exige `change_note` (o raciocínio).

## Estado após o backfill (30/11/2026)
143 empresas (48 diário, 95 rodízio; +1 em 01/12: OZ Corretora de Câmbio, autorizada IN 701) · 5.419 fatos atuais (2.616 alta, 2.226 média, 577 baixa; 288 hipóteses) · 129 substituídos · 60 retratados pela verificação · 711 pessoas (252 decisores) · 234 eventos · 529 perguntas abertas · 964 fontes · nenhum fato sem fonte.
Lacunas: limite de buscas esgotado na Etapa 2 → rodízio mais raso (média 5,7 camadas vs 7,7 no diário; 45 empresas com < 6 camadas; 38 camadas bloqueadas e 236 parciais em `layer_coverage`). O rodízio diário de 15 dias completa essas camadas — os slots foram redistribuídos em 30/11 para equilibrar empresas fracas entre os dias.
Os dossiês renderizados em markdown e o `backfill/RELATORIO.md` ficaram na sessão do backfill (push não autorizado lá); o banco é a fonte da verdade e `dossier_json` reconstrói qualquer dossiê.
