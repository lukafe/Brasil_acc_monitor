"""Normalização e diff das listas do BCB (SPSAV / instituições autorizadas).

Uso típico (caminho reserva, numa tarefa agendada):
    rows = normalize_pedidos(json_lista1) + normalize_autorizadas(json_lista2)
    mudancas = diff(rows_ontem, rows)
"""
from __future__ import annotations

import re
from typing import Iterable

PEDIDO = "pedido_spsav"
AUTORIZADA = "autorizada"

_TAG = re.compile(r"<[^>]+>")
_SPACES = re.compile(r"\s+")


def cnpj_root(raw: str | None) -> str:
    """Raiz do CNPJ com 8 dígitos (aceita '66.643.089', '4062902', CNPJ completo)."""
    digits = re.sub(r"\D", "", raw or "")
    if not digits:
        return ""
    if len(digits) > 8:  # CNPJ completo (14) -> raiz
        digits = digits[:8] if len(digits) == 14 else digits[-8:]
    return digits.zfill(8)


def clean_name(raw: str | None) -> str:
    return _SPACES.sub(" ", _TAG.sub(" ", raw or "")).strip()


def _conteudo(payload) -> list[dict]:
    if isinstance(payload, dict):
        return payload.get("conteudo") or []
    return list(payload or [])


def normalize_pedidos(payload) -> list[dict]:
    return [
        {
            "source_list": PEDIDO,
            "cnpj_root": cnpj_root(r.get("CNPJ")),
            "name": clean_name(r.get("Title")),
            "modality": (r.get("Modalidade") or "").strip(),
            "process_status": (r.get("Fase") or "").strip(),
            "raw": r,
        }
        for r in _conteudo(payload)
    ]


def normalize_autorizadas(payload) -> list[dict]:
    return [
        {
            "source_list": AUTORIZADA,
            "cnpj_root": cnpj_root(r.get("CNPJ")),
            "name": clean_name(r.get("Title")),
            "modality": (r.get("TipoAtuacao") or "").strip(),
            "process_status": "Autorizada",
            "raw": r,
        }
        for r in _conteudo(payload)
    ]


def _index(rows: Iterable[dict]) -> dict[tuple, dict]:
    return {(r["source_list"], r["cnpj_root"]): r for r in rows}


def diff(previous: Iterable[dict], current: Iterable[dict]) -> dict[str, list]:
    """Compara dois snapshots normalizados. Chave: (lista, raiz do CNPJ)."""
    prev, cur = _index(previous), _index(current)
    out = {"novas": [], "removidas": [], "mudou_fase": [], "mudou_modalidade": []}
    for key, row in cur.items():
        old = prev.get(key)
        if old is None:
            out["novas"].append(row)
            continue
        if old["process_status"] != row["process_status"]:
            out["mudou_fase"].append({**row, "antes": old["process_status"]})
        if old["modality"] != row["modality"]:
            out["mudou_modalidade"].append({**row, "antes": old["modality"]})
    out["removidas"] = [row for key, row in prev.items() if key not in cur]
    return out


def health(previous: list[dict], current: list[dict], max_drop: float = 0.10) -> list[str]:
    """Alertas de saúde: lista vazia ou queda brusca no total de uma lista."""
    alerts = []
    for lista in (PEDIDO, AUTORIZADA):
        n_prev = sum(1 for r in previous if r["source_list"] == lista)
        n_cur = sum(1 for r in current if r["source_list"] == lista)
        if n_cur == 0:
            alerts.append(f"{lista}: lista vazia")
        elif n_prev and (n_prev - n_cur) / n_prev > max_drop:
            alerts.append(f"{lista}: total caiu de {n_prev} para {n_cur}")
    return alerts
