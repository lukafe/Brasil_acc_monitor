// Supabase Edge Function "bcb-snapshot"
// Busca as duas listas do BCB, normaliza e grava o snapshot do dia em brasil_monitor.bcb_snapshots.
// Deploy: depois que o schema brasil_monitor existir (chat dos dossiês) com as colunas source_list e cnpj_root.
// Agendamento: pg_cron às 09:00 UTC (06:00 BRT) chamando esta função via pg_net.
import { createClient } from "npm:@supabase/supabase-js@2";

const SOURCES = [
  { list: "pedido_spsav", url: "https://www.bcb.gov.br/api/servico/sitebcb/SPSVAs_autorizacao" },
  { list: "autorizada", url: "https://www.bcb.gov.br/api/servico/sitebcb/ifs-autorizadas-ativos-virtuais" },
] as const;

const cnpjRoot = (raw?: string) => {
  let d = (raw ?? "").replace(/\D/g, "");
  if (!d) return "";
  if (d.length === 14) d = d.slice(0, 8);
  return d.padStart(8, "0");
};
const cleanName = (raw?: string) => (raw ?? "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();

Deno.serve(async () => {
  const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, {
    db: { schema: "brasil_monitor" },
  });
  const today = new Date().toISOString().slice(0, 10);
  const stats: Record<string, number> = {};
  const errors: Record<string, string> = {};
  const rows: Record<string, unknown>[] = [];

  for (const s of SOURCES) {
    try {
      const res = await fetch(s.url, { headers: { accept: "application/json" } });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const conteudo: Record<string, string>[] = (await res.json())?.conteudo ?? [];
      if (!conteudo.length) throw new Error("lista vazia");
      stats[s.list] = conteudo.length;
      for (const r of conteudo) {
        rows.push({
          snapshot_date: today,
          source_list: s.list,
          cnpj: r.CNPJ,
          cnpj_root: cnpjRoot(r.CNPJ),
          name: cleanName(r.Title),
          modality: (s.list === "pedido_spsav" ? r.Modalidade : r.TipoAtuacao)?.trim() ?? "",
          process_status: s.list === "pedido_spsav" ? (r.Fase ?? "").trim() : "Autorizada",
          raw: r,
        });
      }
    } catch (e) {
      errors[s.list] = String(e);
    }
  }

  if (rows.length) {
    const { error } = await db.from("bcb_snapshots").upsert(rows, {
      onConflict: "snapshot_date,source_list,cnpj_root,modality",
    });
    if (error) errors.db = error.message;
  }

  const status = Object.keys(errors).length ? (rows.length ? "parcial" : "erro") : "ok";
  await db.from("runs").insert({
    run_type: "bcb_snapshot",
    finished_at: new Date().toISOString(),
    status,
    stats,
    errors,
  });

  return new Response(JSON.stringify({ status, stats, errors }), {
    headers: { "content-type": "application/json" },
    status: status === "erro" ? 500 : 200,
  });
});
