# Subfases do BCB: o que cada situação significa

O monitor de processos (API Olinda do BCB) mostra a **situação** de cada pedido: `Em Agenda`, `Em Exame`, `Aguardando recebimento`, `Aguardando manifestação do titular`… O BCB não publica o que cada uma significa, e a API atualiza por **data-base** (granularidade de ~1 mês), então duração exata de fase não é observável.

Para o Radar explicar uma mudança de status, ele junta três coisas (`brasil_monitor.subfase_contexto('<situação>')`):

1. **Glossário** (`brasil_monitor.subfase_glossario`): a leitura atual de cada situação, com o nível de confiança — `hipotese` (dedução do histórico), `evidencia_cliente` (confirmada por casos de clientes) ou `oficial` (fonte do BCB).
2. **Fluxo de pedidos** (de `bcb_monitor.eventos`): quantos pedidos estão na situação hoje, de onde vieram e para onde foram. Ex. (01/12/2026): de `Em Agenda` saíram 48 para `Em Exame` e 1 para `Aguardando recebimento`; 18 voltaram de `Em Exame` para `Em Agenda`.
3. **Evidências de clientes** (`brasil_monitor.subfase_evidencias`): o que aconteceu com clientes da CertiK quando o status deles mudou.

## Como registrar uma evidência

Quem acompanha o processo de um cliente (Lígia, Vitor, Lucas) registra o que aconteceu perto da mudança de status:

```sql
insert into brasil_monitor.subfase_evidencias (company_id, numero_pe, situacao, data, o_que_aconteceu, fonte, registrado_por)
values (
  (select id from brasil_monitor.companies where brand = 'BBrasil (Binance)'),
  '311129', 'Em Exame', '2026-10-20',
  'BCB enviou exigência sobre a política de custódia 10 dias antes da mudança',
  'email do cliente', 'Lígia'
);
```

Ou mande no Slack/chat ("Binance: entrou em Em Exame em 20/10, uma semana depois de mandarmos o relatório de pentest") e o Claude registra.

Quando houver evidência suficiente para uma situação, atualize o glossário:

```sql
update brasil_monitor.subfase_glossario
set significado = '...', confianca = 'evidencia_cliente', atualizado_em = now()
where situacao = 'Aguardando recebimento';
```

## O que mais ajuda agora
A linha do tempo de 3–4 clientes que já passaram por etapas do processo: data do protocolo, exigências recebidas (e o que pediam), envio de relatórios (pentest, auditoria de custódia, certificação IN 701) e as datas em que o status mudou no BCB.
