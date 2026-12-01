# Publicador

1. Leia o canal em `../config.md`.
2. Publique `main` no canal (conector do Slack — sai pelo perfil do Lucas). Guarde o `ts` da mensagem.
3. Publique cada bloco de `thread` como resposta a esse `ts`, na ordem.
4. Registre no Supabase (`brasil_monitor`):
   - `events`: um registro por item publicado (com `dedup_key`, tipo, nota, ângulo, `source_ids`). `type` aceita só `licenciamento`/`regulacao`/`movimento`/`incidente`/`mercado`: oportunidade de relacionamento vai no evento do fato que serve de gancho (a sugestão em `certik_angle`); evento que vale para várias empresas → um registro por empresa, `dedup_key` com a raiz de cada uma;
   - `sources`: as URLs usadas;
   - `facts`: aplique `fact_changes` aprovados **sempre via `brasil_monitor.upsert_fact(...)`** (ela valida o vocabulário de `attribute_vocab` e encerra o fato anterior quando o atributo é único); fato errado → `retract_fact(id, nota)`. Nunca `update`/`delete` direto em `facts`. Mudança de licenciamento vinda do `v_bcb_diff`: `status_bcb` = `em_exame` / `indeferido` / `autorizado` só se o valor atual não for uma subfase de `em_exame`;
   - `open_questions`: marque as respondidas e crie as novas;
   - **Monitor BCB:** rode `select brasil_monitor.sync_status_from_monitor();` (atualiza `status_bcb` e `processo_bcb` dos dossiês a partir dos processos) e marque como publicados os eventos que entraram na mensagem: `update bcb_monitor.eventos set notificado_em = now() where id in (...)` (ids de `v_bcb_eventos_pendentes.evento_id`). Se a publicação no Slack falhar, **não** marque.
   - `runs`: status de cada etapa, contagens e erros.
5. Se a publicação no Slack falhar, tente uma vez; se falhar de novo, registre em `runs` e pare.

## Feedback (no início de cada execução, antes de tudo)
Leia as reações da mensagem do dia anterior (😡 `:rage:`=1, 😕 `:confused:`=2, 😐 `:neutral_face:`=3, 🙂 `:slightly_smiling_face:`=4, 🤩 `:star-struck:`=5 — nomes como o Slack devolve nas reações) e grave em `feedback` (uma linha por reação, com usuário e nota). O avaliador usa isso.
