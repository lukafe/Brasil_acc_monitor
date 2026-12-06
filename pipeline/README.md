# Pipeline diário — Radar PSAV

Monitoramento diário das ~143 empresas da trilha de ativos virtuais do BCB e do mercado cripto brasileiro, com resumo no Slack do time Brasil da CertiK.

```
05:47  pg_cron bcb_monitor.coletar() ── processos e subfases (API Olinda)
06:00  pg_cron capture_bcb_snapshot() ── listas do site do BCB
03:01–03:35  pg_cron capture_news() + repescagem ── Google News RSS (Bing de reserva): 144 empresas + 12 temas
06:31–06:35  pg_cron capture_news_repescagem() ── 2ª tentativa no Google para quem ficou sem resultado
06:30  pg_cron capture_legislativo() ── tramitação no Senado e na Câmara
06:44  Tarefa agendada do Claude (ORQUESTRADOR.md)
         ├─ BCB: diff + subfases + saúde
         ├─ plano_do_dia(): lotes prontos no banco
         ├─ news_do_dia() → mercado + 6 agentes de conta (sonnet), em paralelo
         ├─ Avaliador → Verificador → Redator
         └─ Publicador: Slack (#radar-psav-brasil) + Supabase
Sextas  Analista semanal
```

| Pasta/arquivo | O que é |
|---|---|
| `ORQUESTRADOR.md` | prompt da tarefa agendada |
| `config.md` | canal, horários, base |
| `coletor_bcb/` | endpoints do BCB, normalização, diff, Edge Function |
| `agentes/` | prompts de cada agente + contrato dos itens |
| `mensagem/TEMPLATE.md` | formato da mensagem |
| `fontes.md` | fontes por nível |

Os dossiês (base de conhecimento por empresa) e o schema `brasil_monitor` são mantidos em `db/` e `dossie/` (outro fluxo de trabalho).
