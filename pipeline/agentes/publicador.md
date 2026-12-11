# Publicador

1. Leia o canal em `../config.md`.
2. Publique `main` no canal (conector do Slack — sai pelo perfil do Lucas). Guarde o `ts` da mensagem.
3. Publique cada item de `mensagens` (📜 Regulation, 🏢 Universe) como **mensagem nova no canal**, na ordem, logo depois do post principal (sem `thread_ts`). Guarde os `ts`.
3b. Publique cada bloco de `thread` (Mercado, No radar, rodapé) como resposta ao `ts` do post principal, na ordem.
4. Registre no Supabase (`brasil_monitor`):
   - `events`: um registro por item publicado (com `dedup_key`, tipo, nota, ângulo, `source_ids`). Oportunidade de relacionamento usa `type = 'relacionamento'` (aceito desde 01/12), com o fato-gancho em `source_ids`; evento que vale para várias empresas → um registro por empresa, `dedup_key` com a raiz de cada uma;
   - `sources`: as URLs usadas;
   - `facts`: aplique `fact_changes` aprovados **sempre via `brasil_monitor.upsert_fact(...)`** (ela valida o vocabulário de `attribute_vocab` e encerra o fato anterior quando o atributo é único); fato errado → `retract_fact(id, nota)`. Nunca `update`/`delete` direto em `facts`. Mudança de licenciamento vinda do `v_bcb_diff`: `status_bcb` = `em_exame` / `indeferido` / `autorizado` só se o valor atual não for uma subfase de `em_exame`;
   - `open_questions`: marque as respondidas e crie as novas. `status = 'respondida'` exige `answered_by_fact` (id de um fato); se a resposta veio de uma retratação ou não há fato a apontar, use `status = 'descartada'` com `resolution_note`. `layer` aceita só: regulatoria, societaria, produto, onchain, pessoas, contratacoes, fornecedores, imprensa, interna;
   - Detalhes de schema que já quebraram a publicação (03/12): `events.source_ids` é NOT NULL (oportunidade sem fonte → `'{}'`); `upsert_fact` exige `p_layer` igual ao `layer` do atributo em `attribute_vocab` (ex.: `stablecoin_emitida` é `onchain`). Atributo de cardinalidade `multiplo` não encerra o valor antigo sozinho: se o valor antigo deixou de ser verdade, use `retract_fact`;
   - **Ordem (11/12):** `sync_status_from_monitor()` copia a situação do monitor (data-base atrasada) e sobrescreve `status_bcb` mesmo quando a lista do site já mostra `Arquivado`/`Indeferido`/`Autorizada` (Frontrade: arquivada no DOU de 10/12, voltou a `aguardando_manifestacao` após o sync). Rode o sync **primeiro** e só depois aplique com `upsert_fact` o `status_bcb` vindo de `v_bcb_diff`/DOU; e, enquanto o monitor não acompanhar, confira e reaplique o status de lista para empresas cujo snapshot de hoje está `Arquivado`/`Indeferido`/`Autorizada`.
   - **Monitor BCB:** rode `select brasil_monitor.sync_status_from_monitor();` (atualiza `status_bcb` e `processo_bcb` dos dossiês a partir dos processos) e marque como publicados os eventos que entraram na mensagem: `update bcb_monitor.eventos set notificado_em = now() where id in (...)` (ids de `v_bcb_eventos_pendentes.evento_id`). Se a publicação no Slack falhar, **não** marque.
   - `runs`: status de cada etapa, contagens e erros.
5. Se a publicação no Slack falhar, tente uma vez; se falhar de novo, registre em `runs` e pare.

## Feedback (no início de cada execução, antes de tudo)
Leia **todas as mensagens do Radar dos últimos 3 dias** no canal (reais e testes; desde 07/12 cada edição tem o post principal mais as mensagens de Regulation e Universe — leia reações e threads de todas), porque o time reage e comenta horas depois da publicação:
- **Reações** (escala desde 01/12: 1️⃣ `:one:`=1, 2️⃣ `:two:`=2, 3️⃣ `:three:`=3, 🔥 `:fire:`=4 — nomes como o Slack devolve; outras reações são ignoradas): uma linha em `feedback` por reação (`message_ts`, `message_date`, `score`, `user_name` se o Slack informar, `raw`).
- **Comentários** de pessoas (não do Lucas-bot, ou seja, respostas na thread de qualquer mensagem do Radar que não são blocos do Radar): uma linha com `comentario` (texto), `reply_ts`, `user_name` e `score` nulo.
A tabela tem índice único: use `insert … on conflict do nothing` para não duplicar o que já foi gravado.
O avaliador e o redator recebem as notas e os comentários dos últimos 14 dias: comentário recorrente vira ajuste de critério (ex.: "trazer mais Congresso"). Se um comentário pede algo que o pipeline ainda não faz, registre em `runs.errors` como `pedido_do_time` para o Lucas ver.
