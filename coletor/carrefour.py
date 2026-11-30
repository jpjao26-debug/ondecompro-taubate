"""Coletor do Carrefour Hiper Taubaté (Av. Charles Schnneider · Barranco) — preço de "Retirar na loja".

O mercado online do Carrefour (mercado.carrefour.com.br) é feito na plataforma VTEX. Quando a pessoa
escolhe "Selecionar uma loja → Taubaté → Hiper Taubaté Charles", o site passa a usar a "região" dessa loja,
e a busca devolve só o que está à venda nela, com o preço dela (conferido em 30/11/2026: muda de
preço em relação ao site nacional, ex.: café, leite e óleo).
Usamos a mesma busca do site, direto no endereço da VTEX (sem a proteção do site principal).

O Carrefour Bairro de Taubaté não atende pelo site (sem retirada nem entrega), então não entra aqui.
"""
import time

import requests

from . import vtex
from .comum import log, sessao

BASE = "https://carrefourbrfood.vtexcommercestable.com.br"
SITE = "https://mercado.carrefour.com.br"
BUSCA = f"{BASE}/api/io/_v/api/intelligent-search/product_search"
# região da loja "Hiper Taubaté Charles" (é o que o site grava quando você escolhe essa loja)
REGIAO = "v2.E6BC77CEDECA41EA9C52ACCABC22FB03"
LIMITE_BUSCA = 2500
MINIMO = 1000  # a loja tem uns 13 mil itens; bem menos que isso = a região mudou no site

# só os departamentos de supermercado (o site também vende pneus, TV, móveis…)
DEPARTAMENTOS = {
    "mercearia", "bebidas", "frios-e-laticinios", "padaria-e-matinais", "congelados",
    "acougue-e-peixaria", "hortifruti", "pratos-prontos-e-massas-frescas", "limpeza-e-lavanderia",
    "higiene-e-perfumaria", "bebe-e-infantil", "pet-care", "utilidades-domesticas",
}


def _pagina(s, caminho, pagina):
    for tentativa in range(4):
        try:
            r = s.get(f"{BUSCA}/{caminho}", timeout=60, params={
                "query": "", "count": 50, "page": pagina, "regionId": REGIAO,
                "hideUnavailableItems": "true", "sort": "name:asc"})
            if r.status_code == 200:
                return r.json()
        except (requests.RequestException, ValueError):
            pass
        time.sleep(3 * (2 ** tentativa))
    raise RuntimeError(f"Carrefour: busca falhou em {caminho} página {pagina}")


def _listar(s, caminho, filhos, nome, saida, vistos, limite_paginas):
    j = _pagina(s, caminho, 1)
    total = j.get("recordsFiltered") or 0
    if total > LIMITE_BUSCA and filhos:
        for f in filhos:
            slug = f["url"].rstrip("/").split("/")[-1]
            nivel = caminho.count("category-") + 1
            _listar(s, f"{caminho}/category-{nivel}/{slug}", f.get("children") or [], nome,
                    saida, vistos, limite_paginas)
        return
    pagina = 1
    while True:
        for p in j.get("products") or []:
            for it in p.get("items") or []:
                if it.get("itemId") not in vistos:
                    vistos.add(it.get("itemId"))
                    saida.append((p, it, nome))
        if not j.get("products") or pagina * 50 >= min(total, LIMITE_BUSCA) or (limite_paginas and pagina >= limite_paginas):
            break
        pagina += 1
        time.sleep(vtex.PAUSA)
        j = _pagina(s, caminho, pagina)


def _oferta(it):
    for v in it.get("sellers") or []:
        o = v.get("commertialOffer") or {}
        if o.get("Price") and (o.get("AvailableQuantity") or 0) > 0:
            return o
    return None


def coletar(limite_paginas=None):
    s = sessao()
    arvore = s.get(f"{BASE}/api/catalog_system/pub/category/tree/3", timeout=60).json()
    lista, vistos = [], set()
    for d in arvore:
        slug = d["url"].rstrip("/").split("/")[-1]
        if slug not in DEPARTAMENTOS:
            continue
        antes = len(lista)
        try:
            _listar(s, f"category-1/{slug}", d.get("children") or [], d["name"], lista, vistos, limite_paginas)
        except RuntimeError as e:
            log(str(e))
        log(f"Carrefour · {d['name']}: +{len(lista) - antes} à venda no Hiper Taubaté (total {len(lista)})")
    if not limite_paginas and len(lista) < MINIMO:
        raise RuntimeError(f"Carrefour: só {len(lista)} itens na loja de Taubaté; a região da loja pode ter mudado no site")
    produtos = []
    for p, it, depto in lista:
        o = _oferta(it)
        if not o:
            continue
        p = dict(p, linkText=(p.get("link") or "").strip("/").removesuffix("/p") or p.get("linkText"))
        produtos.append(vtex.item("carrefour", SITE, p, it, depto, o["Price"], o.get("ListPrice"), True))
    return produtos


def encartes():
    return []
