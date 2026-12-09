# Configuração do pipeline diário

| Item | Valor |
|---|---|
| Canal do Slack | `#radar-psav-brasil` (ID `C0CN50X6APN`) — privado; em teste com Lucas, Vitor Fernandes e Lígia Kirsten (desde 01/12) |
| Remetente | perfil do Lucas (conector do Slack) |
| Monitor de processos do BCB (pg_cron `bcb-monitor-psav-diario`) | 05:47 BRT |
| Snapshot das listas do BCB (pg_cron `brasil-monitor-bcb-snapshot`) | 06:00 BRT |
| Notícias Google News/Bing RSS (pg_cron `brasil-monitor-news-b00..b23`) | 03:02–03:25 BRT (madrugada, desde 07/12) |
| Aquecimento + repescagem do Google News (`brasil-monitor-news-warmup`, `…-madrugada-repescagem-0..2`, `…-repescagem-0..2`) | 03:01, 03:31–03:35 e 06:31–06:35 BRT |
| Congresso: Senado + Câmara (pg_cron `brasil-monitor-legislativo`) | 06:30 BRT |
| Tarefa agendada (coleta + publicação) | começa 06:44 BRT, publica ~07:15 |
| Base de dados | Supabase, projeto GTM-RAISE, schema `brasil_monitor` |
| Avaliação no fim de cada mensagem | 1️⃣ · 2️⃣ · 3️⃣ · 🔥 |

## Pessoas do time no Slack (para marcar no report)
| Pessoa | Slack ID | Marcação |
|---|---|---|
| Lucas Ceccon | U09MYJY543Z | `<@U09MYJY543Z>` |
| Lígia Kirsten | U0B4FL7TCRF | `<@U0B4FL7TCRF>` |
| Vitor Fernandes | U0BEHU6ADV5 | `<@U0BEHU6ADV5>` |
| Stefano Martinelli | U0451D9JUBH | `<@U0451D9JUBH>` (entrou em 04/12) |
| Jason Jiang (CBO) | U020V6NKWNQ | `<@U020V6NKWNQ>` (entrou em 09/12; marcar só no welcome ou se for owner) |
| Chenglu (Emma) Xia (Data Analyst) | U03EAMJAK1T | `<@U03EAMJAK1T>` (entrou em 09/12; idem) |
| Yishu Dai (Sales Operations) | U031AU8LT33 | `<@U031AU8LT33>` (entrou em 09/12; idem) |
| Danilo Pantani | U0CQ4NK2RPW | `<@U0CQ4NK2RPW>` (entrou em 09/12; idem) |

## Edições de fim de semana
Decisão do Lucas (07/12/2026): o Radar sai **todos os dias, inclusive sábado e domingo**, no mesmo horário. Não pergunte mais isso no rodapé.
