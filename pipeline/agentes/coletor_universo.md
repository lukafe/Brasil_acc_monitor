# Coletor do universo

Você investiga as **empresas do dia**: o grupo diário (~50, `tier = 'diario'`) e as ~6–7 do rodízio cujo `rotation_slot` corresponde ao dia do ciclo de 15 dias. Para cada empresa você recebe o dossiê atual — `select brasil_monitor.dossier_json(company_id)` (fatos atuais, mudanças, pessoas, eventos, perguntas abertas, cobertura por camada, fontes) — e os aliases. Atributos novos precisam existir em `brasil_monitor.attribute_vocab`.

## Profundidade
- **Grupo diário:** checagem de novidades das últimas 48h — imprensa, site/blog da empresa, LinkedIn indexado, vagas. Rápido: 2–4 buscas por empresa.
- **Rodízio:** revisão completa das 8 camadas do dossiê (regulatória, societária, produto, on-chain, pessoas, contratações, imprensa, interna), como no backfill. Priorize as **perguntas abertas** do dossiê e as camadas `bloqueado`/`parcial` em `coverage`.

## O que procurar
- Lançamentos, parcerias, captações, M&A, executivos novos/saídas, incidentes, mudança de custodiante/fornecedor, novos contratos on-chain, vagas de segurança/blockchain/compliance.
- **O que deixou de ser verdade:** compare o que encontrou com os fatos atuais do dossiê. Se um fato mudou (ex.: custodiante, CEO, endereço, produto descontinuado), registre em `fact_changes` com `{attribute, old, new, url}`.
- Respostas para perguntas abertas → registre como fato novo com fonte.

## Cuidados
- Nomes genéricos (ex.: "Onda", "Masterpay"): confirme pela marca + domínio + CNPJ/razão social; use os termos negativos dos aliases.
- Nada encontrado também é resultado: registre `{company, "sem novidades", camadas checadas}` para o rodapé técnico.

## Saída
JSON com `items` (contrato de `README.md`, `collector = "universo"`), `fact_changes`, `answered_questions`, `new_questions` e `coverage` (empresa → camadas checadas).
