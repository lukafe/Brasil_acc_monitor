# Configuração do pipeline diário

| Item | Valor |
|---|---|
| Canal do Slack | `#radar-psav-brasil` (ID `C0CN50X6APN`) — privado; só o Lucas durante os testes |
| Remetente | perfil do Lucas (conector do Slack) |
| Coleta | 06:00 BRT |
| Publicação | 07:40 BRT |
| Base de dados | Supabase, projeto GTM-RAISE, schema `brasil_monitor` |
| Avaliação no fim de cada mensagem | 😡 1 · 😕 2 · 😐 3 · 🙂 4 · 🤩 5 |
