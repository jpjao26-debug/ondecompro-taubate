"""Max Atacadista Taubaté (Av. dos Imigrantes, esquina com a Av. Carlos Pedroso da Silveira) — só encartes.

As ofertas vêm do mesmo serviço do Grupo Muffato usado pelo app de Maringá, que separa os
encartes por número de loja. O número da loja de Taubaté é descoberto sozinho na primeira vez
(procurando o encarte cujo arquivo cita Taubaté) e fica guardado em dados/max_loja.json.
"""
import re
from concurrent.futures import ThreadPoolExecutor

from .comum import DADOS, ler_json, log, salvar_json, sessao, sem_acento

API = "https://institucional.supermuffato.com.br/webtools/services/api/sm-rds-ofertas.php"
CIDADE = "taubate"
ARQ_LOJA = DADOS / "max_loja.json"
FAIXA = range(1, 241)
# lojas 116 e 118 recebem o encarte "semanal max SJ Campos e Taubaté" (conferido em 30/11/2026)
LOJA_PADRAO = 116


def coletar(limite_paginas=None):
    return []  # sem catálogo online: os preços vêm do encarte


def _ofertas(s, loja):
    try:
        return s.get(API, params={"action": "getOffers", "store": str(loja)}, timeout=30).json()
    except Exception:
        return {}


def _cita_cidade(j):
    for o in j.get("offers") or []:
        for fl in o.get("flyer") or []:
            for it in fl.get("item") or []:
                if CIDADE in sem_acento(str(it.get("image") or "")).lower():
                    return True
    return False


def _descobrir_loja(s):
    salvo = ler_json(ARQ_LOJA) or {"loja": LOJA_PADRAO}
    if salvo.get("loja"):
        j = _ofertas(s, salvo["loja"])
        if not (j.get("offers")) or _cita_cidade(j):
            return salvo["loja"], j
    log("Max · procurando o número da loja de Taubaté…")
    with ThreadPoolExecutor(max_workers=8) as ex:
        resultados = list(ex.map(lambda n: (n, _ofertas(s, n)), FAIXA))
    achadas = [(n, j) for n, j in resultados if _cita_cidade(j)]
    if not achadas:
        log("Max · não achei encarte de Taubaté publicado agora")
        return salvo.get("loja"), _ofertas(s, salvo["loja"]) if salvo.get("loja") else {}
    loja, j = achadas[0]
    salvar_json(ARQ_LOJA, {"loja": loja})
    log(f"Max · loja de Taubaté é a {loja}")
    return loja, j


def encartes():
    s = sessao()
    loja, j = _descobrir_loja(s)
    if not loja:
        return []
    saida = []
    for o in j.get("offers") or []:
        for fl in o.get("flyer") or []:
            imgs = [it for it in fl.get("item") or [] if str(it.get("type")) == "1" and it.get("image")]
            if not imgs:
                continue
            imgs.sort(key=lambda it: int(it.get("position") or 0))
            urls = []
            for it in imgs:
                u = it["image"]
                u = ("https:" + u if u.startswith("//") else u).replace(" ", "%20")
                if u not in urls:
                    urls.append(u)
            saida.append({"mercado": "max", "titulo": "Ofertas Max Atacadista", "inicio": None, "fim": None,
                          "periodo": None, "imagens": urls})
    return saida
