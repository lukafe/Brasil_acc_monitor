# Agentes do pipeline diário

Cada arquivo desta pasta é o prompt de um agente. O orquestrador (`../ORQUESTRADOR.md`) monta o dia com `plano_do_dia()` e `news_do_dia()` (notícias já capturadas no banco), roda mercado e agentes de conta em paralelo, junta tudo e passa pelo avaliador → verificador → redator → publicador.

| Agente | Arquivo | Tipo | Entrada | Saída |
|---|---|---|---|---|
| Coletor BCB | `../coletor_bcb/` | código | endpoints do BCB | snapshot + diff |
| Coletor de mercado | `coletor_mercado.md` | LLM (sonnet) | fontes regulatórias e imprensa | itens |
| Notícias (Google News RSS) | `brasil_monitor.capture_news` | código (pg_cron) | ~144 empresas + 12 temas | `news_raw` / `news_do_dia()` |
| Agente de conta | `conta.md` | LLM (sonnet) | lote de ~9 empresas do dia + sinais | itens, mudanças de fato, oportunidades (sem rascunho desde 07/12) |
| Avaliador | `avaliador.md` | LLM | todos os itens + dossiês + log de 7 dias | itens classificados |
| Verificador | `verificador.md` | LLM | itens com nota ≥ 3 | itens aprovados/reprovados |
| Redator | `redator.md` | LLM | itens aprovados + diff do BCB + saúde | post + thread |
| Publicador | `publicador.md` | ferramentas | mensagem | Slack + registros no Supabase |
| Analista semanal | `analista_semanal.md` | LLM | dossiês + eventos da semana | post de sexta |

## Contrato do "item" (o que todo coletor devolve)

```json
{
  "collector": "mercado | conta | bcb",
  "company_id": "uuid de brasil_monitor.companies ou null (evento de mercado)",
  "company_name": "Wynx Exchange",
  "headline": "frase curta, nas palavras do agente (não copiar o título da fonte)",
  "summary": "2-3 frases parafraseadas",
  "urls": ["https://..."],
  "published_at": "AAAA-MM-DD ou null",
  "source_level": "A_oficial | B_imprensa | C_sinal | interna",
  "people": ["nome (cargo)"],
  "notes": "qualquer dúvida de identidade ou contexto"
}
```

O **avaliador** acrescenta: `type`, `subtype`, `relevance` (1–5), `reading` (leitura à luz do dossiê), `certik_angle`, `entity_confidence` (alta/média/baixa), `fact_changes` ([{attribute, old, new}]), `dedup_key` (`{company_id|mercado}:{tipo}:{resumo-curto}`).
O **verificador** acrescenta: `verified` (true/false) e `verification_notes`.

## Regras comuns a todos os agentes
1. Todo item tem pelo menos um link que o sustenta. Sem link, não existe.
2. Parafrasear; não copiar trechos longos das fontes.
3. Dúvida se a notícia é da empresa certa → registrar em `notes`, nunca afirmar.
4. Só leitura em planilha, Gmail, HubSpot. Ninguém envia mensagem a terceiros.
5. Datas em ISO. Texto dos agentes pode ser em português; a mensagem publicada sai em inglês (ver `../mensagem/TEMPLATE.md`).
