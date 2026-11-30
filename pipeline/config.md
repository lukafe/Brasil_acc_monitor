# Configuração do pipeline diário

| Item | Valor |
|---|---|
| Canal do Slack | `#radar-psav-brasil` (ID `C0CN50X6APN`) — privado; só o Lucas durante os testes |
| Remetente | perfil do Lucas (conector do Slack) |
| Snapshot do BCB (Edge Function) | 06:00 BRT |
| Tarefa agendada (coleta + publicação) | começa 07:00 BRT, publica ~07:40 |
| Base de dados | Supabase, projeto GTM-RAISE, schema `brasil_monitor` |
| Avaliação no fim de cada mensagem | 😡 1 · 😕 2 · 😐 3 · 🙂 4 · 🤩 5 |
