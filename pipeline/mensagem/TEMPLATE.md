# Modelo da mensagem diária

Escrita pelo **redator**, publicada pelo **publicador** em `#radar-psav-brasil` (ver `config.md`). Formato: **markdown padrão** — o conector do Slack converte (`**negrito**`, `_itálico_`, `[texto](url)`). **Idioma: inglês** desde 04/12/2026 (o canal tem gente que não lê português). Termos oficiais brasileiros ficam no original com a tradução na primeira vez (ex.: "Em Exame" (under review), CAE, Res. BCB 520). Desde 07/12 não há rascunhos de mensagem para contatos. O Slack acrescenta "Sent using Claude" no fim do post.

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

🤝 **Keep the relationship** ({N})
• {💼|🤝|📣} **{Empresa}**: {gancho em 1 linha} → {tipo de interação} com {contato (cargo)}
• **{Empresa}**: follow-up devido — {o que está em aberto}, {N} dias sem resposta → {tipo de interação}

🔄 **Changed** ({N})
• {Empresa}: {fato antigo} → {fato novo}

🎯 **Suggested actions** (máx. 3)
• {ação concreta} · owner: {owner}

_Regulation and Universe below as separate posts · market and footer in the thread_ 👇
How useful was today? 1️⃣ · 2️⃣ · 3️⃣ · 🔥
```

Seções sem conteúdo **somem** (não escrever "nenhum"). Exceção: Licenciamento sempre aparece — com "Sem mudanças no BCB" ou com o alerta de falha.

**Dia sem nada relevante:** `🇧🇷 *Radar PSAV · {dia}* — Sem mudanças no BCB e nada relevante nas contas hoje. {N} notícias de mercado na thread.` + linha de avaliação.
Só diga "Sem mudanças no BCB" se o monitor e o snapshot de hoje foram lidos; se não houve leitura nova (ex.: execução antes das 05:47/06:00), mostre o bloco de Licenciamento com o ⚠️ e o motivo. Se a coleta voltou vazia por falha ou cobertura fraca (buscas sem resultado recente, portais que não abriram), diga isso no post e não use "nada relevante".

## Mensagens independentes (no canal, logo após o post principal, nesta ordem)

1. **📜 Regulation** — cada item: título, 1–2 linhas do que muda e por que importa, se é _obrigação efetiva_, _necessidade potencial_ ou _oportunidade comercial_, `[fonte](url)`. Tramitações do Congresso num sub-bloco **🏛️ Congresso**: projeto, o que aconteceu, próximo passo esperado, link oficial.
2. **🏢 Universe** — por empresa: **Quem é** (o que faz, situação no BCB, relação com a CertiK e owner com papel), o que aconteceu (com as partes envolvidas), leitura à luz do dossiê, o que ainda não se sabe, ângulo CertiK, links.

Cada uma é uma mensagem nova no canal (não resposta na thread). Bloco sem conteúdo não é publicado.

## Thread do post principal (uma resposta por bloco)

1. **📰 Mercado** — 3–8 itens de mercado que não são de contas do universo.
2. **🔭 No radar (sinal fraco)** — só em dia fraco.
3. **🧾 Rodapé técnico** — no máximo 3 linhas:
```
🧾 BCB ✅ · News ✅ · Congress ✅ · Collectors ✅
{opcional} Dossier check: {sinal a conferir} · {quem}
{opcional} Correction: {erro de ontem corrigido} · {quem}
```
Falha vira ⚠️ + motivo curto na própria linha de status. Detalhes (buscas, descartes, cobertura) ficam só em `runs`.

Sem bloco de rascunhos (removido em 07/12, feedback do Lucas).

## Regras de redação
- Títulos de seção sempre em inglês, como no modelo acima: _Licensing, Keep the relationship, Changed, Suggested actions_ (23/12 saíram três em português porque o modelo os trazia assim).
- Todo item tem link. Sem link, não entra.
- Uma linha por item no post principal; detalhes vão para as mensagens de Regulation e Universe.
- Nomes das empresas pela marca (não razão social), com a razão social só quando houver ambiguidade.
- Datas DD/MM. Sem jargão interno não explicado.
- Lucas, Lígia, Vitor e Stefano aparecem sempre marcados (`<@ID>`, IDs em `config.md`), inclusive em `owner:`; demais nomes, sem marcação.
- Serviços da CertiK pelos nomes atuais: pentest, auditoria de custódia, Proof of Reserves, Smart Contract Security Assessment (nunca "SC Audit"), CertiK Compliance.

## Exemplo real
Primeira mensagem de teste (30/11/2026): https://certik.slack.com/archives/C0CN50X6APN/p1796048728400589
