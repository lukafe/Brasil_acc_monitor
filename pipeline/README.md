# Pipeline diário — Radar PSAV

Monitoramento diário das ~143 empresas da trilha de ativos virtuais do BCB e do mercado cripto brasileiro, com resumo no Slack do time Brasil da CertiK.

```
06:00  Edge Function bcb-snapshot (Supabase) ── grava snapshot do BCB
07:00  Tarefa agendada do Claude (ORQUESTRADOR.md)
         ├─ BCB: diff + saúde
         ├─ Coletores em paralelo: mercado · universo · relacionamento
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
