# Modelo da mensagem diária

Escrita pelo **redator**, publicada pelo **publicador** em `#radar-psav-brasil` (ver `config.md`). Formato: **markdown padrão** — o conector do Slack converte (`**negrito**`, `_itálico_`, `[texto](url)`, `> citação` para rascunhos). **Idioma: inglês** desde 04/12/2026 (o canal tem gente que não lê português). Termos oficiais brasileiros ficam no original com a tradução na primeira vez (ex.: "Em Exame" (under review), CAE, Res. BCB 520). Rascunhos para contatos externos ficam no idioma da conversa com o contato (em geral português). O Slack acrescenta "Sent using Claude" no fim do post.

## Post principal (curto — cabe numa tela)

Data e título: use a data de **hoje no fuso America/Sao_Paulo** (não a do snapshot). Se a execução não for a agendada das 06:44 (`run_type = 'manual'` ou disparo fora do horário), o título termina com ` · 🧪 teste`. Nada de outros rótulos ("1ª execução" etc.).

```
{funny good morning tagging <@U09MYJY543Z> <@U0B4FL7TCRF> <@U0BEHU6ADV5> <@U0451D9JUBH>}

🇧🇷 **Radar PSAV · {dia da semana} {DD/MM}**
_TL;DR: {N} mudanças no BCB · {N} regulação · {N} contas · {N} oportunidades_

🏛 **Licenciamento**
• {Empresa}: {antes} → {depois} — _{o que a subfase indica, em poucas palavras} ({hipótese | evidência de cliente | oficial})_
• Pedido novo: {Empresa} ({modalidade})
_Placar: {X} em exame · {Y} autorizadas (IN 701) · {Z} indeferidas_
{se falhou: ⚠️ BCB não lido hoje — {motivo}}

🤝 **Manter relacionamento** ({N})
• {💼|🤝|📣} **{Empresa}**: {gancho em 1 linha} → {tipo de interação}
• **{Empresa}**: follow-up devido — {o que está em aberto}, {N} dias sem resposta → {tipo de interação}

🔄 **Mudou** ({N})
• {Empresa}: {fato antigo} → {fato novo}

🎯 **Ações sugeridas** (máx. 3)
• {ação concreta} · owner: {owner}

_Detalhes, links e rascunhos na thread_ 👇
How useful was today? 1️⃣ · 2️⃣ · 3️⃣ · 🔥
```

Seções sem conteúdo **somem** (não escrever "nenhum"). Exceção: Licenciamento sempre aparece — com "Sem mudanças no BCB" ou com o alerta de falha.

**Dia sem nada relevante:** `🇧🇷 *Radar PSAV · {dia}* — Sem mudanças no BCB e nada relevante nas contas hoje. {N} notícias de mercado na thread.` + linha de avaliação.
Só diga "Sem mudanças no BCB" se o monitor e o snapshot de hoje foram lidos; se não houve leitura nova (ex.: execução antes das 05:47/06:00), mostre o bloco de Licenciamento com o ⚠️ e o motivo. Se a coleta voltou vazia por falha ou cobertura fraca (buscas sem resultado recente, portais que não abriram), diga isso no post e não use "nada relevante".

## Thread (uma resposta por bloco, nesta ordem)

1. **📜 Regulação** — cada item: título, 1–2 linhas do que muda e por que importa, se é _obrigação efetiva_, _necessidade potencial_ ou _oportunidade comercial_, `[fonte](url)`. Tramitações do Congresso num sub-bloco **🏛️ Congresso**: projeto, o que aconteceu, próximo passo esperado, link oficial.
2. **🏢 Universo** — por empresa: **Quem é** (o que faz, situação no BCB, relação com a CertiK e owner com papel), o que aconteceu (com as partes envolvidas), leitura à luz do dossiê, o que ainda não se sabe, ângulo CertiK, links.
3. **🤝 Rascunhos de relacionamento** — para cada oportunidade (com o tipo 💼 comercial · 🤝 relacionamento · 📣 posicionamento): contexto (owner, último contato, o que está em aberto), gancho com link, e o rascunho da mensagem (curto, no tom do Lucas, pronto para copiar).
4. **📰 Mercado** — 3–8 itens de mercado que não são de contas do universo.
5. **🧾 Rodapé técnico** — status de cada coletor (ok/falhou), nº de itens coletados vs publicados, empresas do rodízio cobertas hoje.

## Regras de redação
- Todo item tem link. Sem link, não entra.
- Uma linha por item no post principal; detalhes vão para a thread.
- Nomes das empresas pela marca (não razão social), com a razão social só quando houver ambiguidade.
- Datas DD/MM. Sem jargão interno não explicado.
- Lucas, Lígia e Vitor aparecem sempre marcados (`<@ID>`, IDs em `config.md`), inclusive em `owner:`; demais nomes, sem marcação.
- Serviços da CertiK pelos nomes atuais: pentest, auditoria de custódia, Proof of Reserves, Smart Contract Security Assessment (nunca "SC Audit"), CertiK Compliance.

## Exemplo real
Primeira mensagem de teste (30/11/2026): https://certik.slack.com/archives/C0CN50X6APN/p1796048728400589
