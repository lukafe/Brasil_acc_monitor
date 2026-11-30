-- Coletor BCB dentro do Postgres (extensão http + pg_cron). Substitui a Edge Function como caminho principal.
-- Aplicado no projeto GTM-RAISE, schema brasil_monitor.

create or replace function brasil_monitor.capture_bcb_snapshot()
returns jsonb
language plpgsql
security definer
set search_path = brasil_monitor, extensions, public
as $$
declare
  r record;
  v_today date := (now() at time zone 'America/Sao_Paulo')::date;
  v_stats jsonb := '{}'::jsonb;
  v_errors jsonb := '{}'::jsonb;
  v_resp record;
  v_payload jsonb;
  v_n int;
  v_status text;
begin
  for r in
    select * from (values
      ('pedido_spsav', 'https://www.bcb.gov.br/api/servico/sitebcb/SPSVAs_autorizacao'),
      ('autorizada',   'https://www.bcb.gov.br/api/servico/sitebcb/ifs-autorizadas-ativos-virtuais')
    ) t(list, url)
  loop
    begin
      select * into v_resp from extensions.http_get(r.url);
      if v_resp.status <> 200 then
        raise exception 'HTTP %', v_resp.status;
      end if;
      v_payload := v_resp.content::jsonb -> 'conteudo';
      v_n := coalesce(jsonb_array_length(v_payload), 0);
      if v_n = 0 then
        raise exception 'lista vazia';
      end if;

      insert into bcb_snapshots (snapshot_date, source_list, cnpj, cnpj_root, name, modality, process_status, raw)
      select distinct on (cnpj_root, modality) *
      from (
        select
          v_today,
          r.list,
          e->>'CNPJ',
          lpad(
            case when length(regexp_replace(coalesce(e->>'CNPJ',''), '\D', '', 'g')) = 14
                 then left(regexp_replace(e->>'CNPJ', '\D', '', 'g'), 8)
                 else regexp_replace(coalesce(e->>'CNPJ',''), '\D', '', 'g') end,
            8, '0') as cnpj_root,
          btrim(regexp_replace(regexp_replace(coalesce(e->>'Title',''), '<[^>]+>', ' ', 'g'), '\s+', ' ', 'g')),
          btrim(coalesce(case when r.list = 'pedido_spsav' then e->>'Modalidade' else e->>'TipoAtuacao' end, '')) as modality,
          case when r.list = 'pedido_spsav' then btrim(coalesce(e->>'Fase','')) else 'Autorizada' end,
          e
        from jsonb_array_elements(v_payload) e
      ) x
      on conflict (snapshot_date, source_list, cnpj_root, modality)
      do update set name = excluded.name, process_status = excluded.process_status,
                    raw = excluded.raw, cnpj = excluded.cnpj;

      v_stats := v_stats || jsonb_build_object(r.list, v_n);
    exception when others then
      v_errors := v_errors || jsonb_build_object(r.list, sqlerrm);
    end;
  end loop;

  v_status := case when v_errors = '{}'::jsonb then 'ok'
                   when v_stats = '{}'::jsonb then 'erro'
                   else 'parcial' end;

  insert into runs (run_type, finished_at, status, stats, errors)
  values ('bcb_snapshot', now(), v_status, v_stats || jsonb_build_object('snapshot_date', v_today), v_errors);

  return jsonb_build_object('status', v_status, 'stats', v_stats, 'errors', v_errors, 'date', v_today);
end
$$;

revoke all on function brasil_monitor.capture_bcb_snapshot() from public, anon, authenticated;

-- Diff entre os dois últimos snapshots (vazio se só existe um dia)
create or replace view brasil_monitor.v_bcb_diff with (security_invoker = on) as
with d as (
  select max(snapshot_date) as cur,
         (select max(snapshot_date) from brasil_monitor.bcb_snapshots
           where snapshot_date < (select max(snapshot_date) from brasil_monitor.bcb_snapshots)) as prev
  from brasil_monitor.bcb_snapshots
),
cur as (select s.* from brasil_monitor.bcb_snapshots s, d where s.snapshot_date = d.cur),
prv as (select s.* from brasil_monitor.bcb_snapshots s, d where s.snapshot_date = d.prev)
select
  coalesce(c.source_list, p.source_list) as source_list,
  coalesce(c.cnpj_root, p.cnpj_root)     as cnpj_root,
  coalesce(c.name, p.name)               as name,
  case when p.id is null then 'nova'
       when c.id is null then 'removida'
       when c.process_status <> p.process_status then 'mudou_fase'
       else 'mudou_modalidade' end       as change,
  p.process_status as status_antes, c.process_status as status_depois,
  p.modality as modalidade_antes,   c.modality as modalidade_depois,
  (select prev from d) as data_antes, (select cur from d) as data_depois,
  co.id as company_id, co.brand
from cur c
full join prv p on c.source_list = p.source_list and c.cnpj_root = p.cnpj_root
left join brasil_monitor.companies co on left(co.cnpj_digits, 8) = coalesce(c.cnpj_root, p.cnpj_root)
where (select prev from d) is not null
  and (p.id is null or c.id is null or c.process_status <> p.process_status or c.modality <> p.modality);

-- Placar do último snapshot
create or replace view brasil_monitor.v_bcb_placar with (security_invoker = on) as
select snapshot_date, source_list, process_status, count(*) as n
from brasil_monitor.bcb_snapshots
where snapshot_date = (select max(snapshot_date) from brasil_monitor.bcb_snapshots)
group by 1, 2, 3;

-- Agenda: todo dia 09:00 UTC = 06:00 BRT
select cron.schedule('brasil-monitor-bcb-snapshot', '0 9 * * *', $cron$select brasil_monitor.capture_bcb_snapshot()$cron$);
