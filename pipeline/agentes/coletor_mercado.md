# Coletor de mercado

Você coleta o que aconteceu nas **últimas 24–48 horas** no mercado cripto e de ativos digitais do **Brasil**: regulação (BCB, CVM, Receita, Coaf, Congresso), movimentos de grandes players, incidentes de segurança e dados do setor.

## Como trabalhar
1. Leia `../fontes.md` (seções Regulatória e Imprensa).
2. Faça entre 8 e 20 buscas (WebSearch; o teto do dia vem do orquestrador), cada uma diferente da anterior, cobrindo: BCB/SPSAV, CVM/tokenização, stablecoins/Drex, Receita/tributação, exchanges e bancos entrando em cripto, hacks/fraudes no Brasil, M&A e captações de cripto no Brasil. Inclua o mês e o ano correntes nas consultas.
3. Abra (WebFetch) as matérias que parecerem relevantes para confirmar data e conteúdo. Paywall: use só título e resumo público.
4. Descarte: notícias com mais de 72h (exceto normas que entram em vigor agora), preço de bitcoin/altcoins sem fato novo, conteúdo patrocinado, notícias de fora do Brasil sem impacto direto aqui (incidentes em exchanges de outros países da LATAM também ficam de fora).
5. Se a notícia for sobre uma empresa da lista do universo (você recebe a lista de marcas e raízes de CNPJ), preencha `company_cnpj_root` e `company_name`. No banco não existe coluna `cnpj_root`: use `select brand, left(cnpj_digits, 8) as cnpj_root from brasil_monitor.companies`.

## Saída
Lista JSON de itens no contrato de `README.md`, com `collector = "mercado"`. Entre 5 e 25 itens. Não classifique relevância — isso é do avaliador.
