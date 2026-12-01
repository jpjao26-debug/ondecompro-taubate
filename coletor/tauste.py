"""Coletor do Tauste Taubaté (loja do CEP 12050-050) — preços da loja online de Taubaté.

O site do Tauste (tauste.com.br/taubate) é feito na plataforma Magento, que tem uma consulta
pública de produtos (GraphQL). Mandando "Store: taubate", ela devolve o catálogo e o preço
da loja de Taubaté (o preço muda de loja para loja; conferido em 30/11/2026).
O robots.txt do site não libera robôs; o uso foi autorizado pelo Tauste por telefone,
para uso sem fins comerciais.
O site não informa o código de barras: a comparação com os outros mercados é pelo nome.
"""
import re
import time

import requests

from .comum import log, sessao

SITE = "https://tauste.com.br"
LOJA = "taubate"
GRAPHQL = f"{SITE}/graphql"
POR_PAGINA = 200
PAUSA = 0.5

# departamentos de supermercado (ficam de fora: festa, autos, jardinagem e as vitrines de marketing)
DEPARTAMENTOS = {
    46: "Mercearia", 1278: "Café da Manhã", 22: "Bebidas Não Alcoólicas", 19: "Bebidas Alcoólicas",
    28: "Frios", 40: "Leites", 25: "Carnes e Aves", 1098: "Churrasco", 52: "Pescados",
    34: "Hortifrúti", 49: "Padaria", 7: "Alimentos Saudáveis", 43: "Limpeza",
    31: "Higiene e Beleza", 55: "Pet Shop", 16: "Bazar",
}

CONSULTA = """
query ($cat: String!, $pag: Int!, $n: Int!) {
  products(filter: {category_id: {eq: $cat}}, pageSize: $n, currentPage: $pag) {
    total_count
    page_info { total_pages }
    items {
      sku name url_key url_suffix stock_status
      small_image { url }
      price_range { minimum_price { final_price { value } regular_price { value } } }
    }
  }
}
"""


def _consultar(s, cat, pagina):
    motivo = "sem resposta"
    for tentativa in range(4):
        try:
            r = s.post(GRAPHQL, json={"query": CONSULTA, "variables": {"cat": str(cat), "pag": pagina, "n": POR_PAGINA}},
                       timeout=90)
            motivo = f"HTTP {r.status_code}: {r.text[:200]!r}"
            if r.status_code == 200:
                j = r.json()
                if j.get("data") and j["data"].get("products"):
                    return j["data"]["products"]
        except (requests.RequestException, ValueError) as e:
            motivo = f"{type(e).__name__}: {str(e)[:200]}"
        time.sleep(3 * (2 ** tentativa))
    raise RuntimeError(f"Tauste: consulta falhou (departamento {cat}, página {pagina}) — {motivo}")


def _item(d, depto):
    preco_info = ((d.get("price_range") or {}).get("minimum_price") or {})
    preco = (preco_info.get("final_price") or {}).get("value")
    de = (preco_info.get("regular_price") or {}).get("value")
    if not preco or d.get("stock_status") != "IN_STOCK":
        return None
    nome = re.sub(r"\s+", " ", d.get("name") or "").strip()
    promo = None
    if de and de > preco + 0.009:
        promo = {"preco": float(preco), "tipo": "Oferta", "ate": None, "preco_de": float(de)}
    foto = (d.get("small_image") or {}).get("url")
    if foto and "placeholder" in foto:
        foto = None
    return {
        "mercado": "tauste",
        "id": f"tauste:{d.get('sku')}",
        "nome": nome,
        "marca": None,
        "ean": None,
        "preco": float(preco),
        "atacado": [],
        "promo": promo,
        "categoria": depto,
        # vendido por peso: o nome termina em "kg" sem número antes (ex.: "Banana Prata Kg")
        "unidade": "kg" if re.search(r"(?i)(?<![\d,.])\s+kg$", nome) else None,
        "url": f"{SITE}/{LOJA}/{d.get('url_key')}{d.get('url_suffix') or '.html'}",
        "foto": foto,
        "disponivel": True,
    }


def coletar(limite_paginas=None):
    s = sessao()
    s.headers.update({"Content-Type": "application/json", "Store": LOJA})
    produtos, vistos, erro = [], set(), None
    for cat, nome in DEPARTAMENTOS.items():
        antes, pagina, total = len(produtos), 1, 1
        try:
            while pagina <= total:
                j = _consultar(s, cat, pagina)
                total = (j.get("page_info") or {}).get("total_pages") or 1
                if limite_paginas:
                    total = min(total, limite_paginas)
                for d in j.get("items") or []:
                    item = _item(d, nome)
                    if item and item["id"] not in vistos:
                        vistos.add(item["id"])
                        produtos.append(item)
                pagina += 1
                time.sleep(PAUSA)
        except RuntimeError as e:
            erro = str(e)
            log(erro)
        log(f"Tauste · {nome}: +{len(produtos) - antes} (total {len(produtos)})")
    if not produtos:
        raise RuntimeError(erro or "Tauste: nenhum produto")
    return produtos


def encartes():
    return []
