"""Testes com registros reais vistos em 30/11/2026. Rodar: python -m pytest pipeline/coletor_bcb"""
from normalize import (AUTORIZADA, PEDIDO, cnpj_root, clean_name, diff, health,
                       normalize_autorizadas, normalize_pedidos)

PEDIDOS_30_11 = {"conteudo": [
    {"CNPJ": "39.695.312", "Title": "Higherway Tech Soluções Ltda.", "Modalidade": "Intermediária", "Fase": "Indeferido"},
    {"CNPJ": "66.643.089", "Title": "Wynx Exchange Sociedade Prestadora de Serviços de Ativos Virtuais S.A.", "Modalidade": "Corretora", "Fase": "Em exame"},
    {"CNPJ": "54.049.320", "Title": "Onda Finance Sociedade Prestadora de Serviços de Ativos Virtuais Ltda.", "Modalidade": "Corretora", "Fase": "Em exame"},
    {"CNPJ": "41.043.469", "Title": "Brasil 8 Sociedade Prestadora de Serviços de Ativos Virtuais <br>Ltda.", "Modalidade": "Corretora", "Fase": "Em exame"},
]}
AUTORIZADAS_30_11 = {"conteudo": [
    {"CNPJ": "00000000", "Title": "BCO DO BRASIL S.A.", "TipoAtuacao": "Custódia/Intermediação"},
    {"CNPJ": "4062902", "Title": "OZ SOCIEDADE CC S.A.", "TipoAtuacao": "Intermediação"},
]}


def test_cnpj_root():
    assert cnpj_root("66.643.089") == "66643089"
    assert cnpj_root("4062902") == "04062902"
    assert cnpj_root("00000000") == "00000000"
    assert cnpj_root("66.643.089/0001-12") == "66643089"


def test_clean_name_strips_html():
    assert clean_name("Brasil 8 Sociedade <br>Ltda.") == "Brasil 8 Sociedade Ltda."


def test_normalize_counts_and_fields():
    p = normalize_pedidos(PEDIDOS_30_11)
    a = normalize_autorizadas(AUTORIZADAS_30_11)
    assert len(p) == 4 and all(r["source_list"] == PEDIDO for r in p)
    assert a[1]["cnpj_root"] == "04062902" and a[1]["source_list"] == AUTORIZADA
    assert "<br>" not in p[3]["name"]


def test_diff_detects_phase_change_new_and_removed():
    ontem = normalize_pedidos(PEDIDOS_30_11)
    hoje_payload = {"conteudo": [dict(r) for r in PEDIDOS_30_11["conteudo"][1:]]}  # Higherway sai
    hoje_payload["conteudo"][0]["Fase"] = "Autorizado"  # Wynx muda de fase
    hoje_payload["conteudo"].append({"CNPJ": "11.111.111", "Title": "Nova SPSAV Ltda.", "Modalidade": "Intermediária", "Fase": "Em exame"})
    d = diff(ontem, normalize_pedidos(hoje_payload))
    assert [r["cnpj_root"] for r in d["mudou_fase"]] == ["66643089"]
    assert d["mudou_fase"][0]["antes"] == "Em exame"
    assert [r["cnpj_root"] for r in d["novas"]] == ["11111111"]
    assert [r["cnpj_root"] for r in d["removidas"]] == ["39695312"]


def test_health_flags_empty_and_drop():
    ontem = normalize_pedidos(PEDIDOS_30_11) + normalize_autorizadas(AUTORIZADAS_30_11)
    assert health(ontem, ontem) == []
    alerts = health(ontem, normalize_autorizadas(AUTORIZADAS_30_11))
    assert any("pedido_spsav: lista vazia" in a for a in alerts)
