"""
bpa.py - Regras do BPA e calculo da distancia ate o proximo nivel.

ESTRUTURAS DE DADOS (e por que):
  * dict  requisitos[req_id] -> {nivel, pilar, custo}   tabela hash: achar um requisito em O(1)
  * set   nc (nao conformes) de cada produtor           sem repeticao: o mesmo requisito nunca conta 2x
  * dict  padrao_por_pilar[pilar] -> set(req_id)        indice: contar erros de um pilar e a
                                                        intersecao  nc & padrao_por_pilar[pilar]
  * set   padrao, ouro                                  indices para separar os dois niveis

REGRAS (PDF do professor, slide "BPA"):
  PADRAO: no maximo 1 erro POR PILAR entre os 21 requisitos do Padrao.
  OURO  : zero erro no Padrao  E  no maximo 1 erro entre os 14 requisitos do Ouro (conta no total).
"""
from collections import defaultdict

NIVEL_SEGUINTE = {"reprovado": "padrao", "padrao": "ouro", "ouro": None}


class Indices:
    def __init__(self, requisitos):
        self.padrao_por_pilar = defaultdict(set)
        self.padrao, self.ouro = set(), set()
        for rid, r in requisitos.items():
            if r["nivel"] == "PADRAO":
                self.padrao_por_pilar[r["pilar"]].add(rid)
                self.padrao.add(rid)
            else:
                self.ouro.add(rid)
        self.pilares = sorted({r["pilar"] for r in requisitos.values()})


def nivel_atual(nc, idx):
    """Nivel do produtor a partir do conjunto de requisitos nao conformes."""
    padrao_ok = all(len(nc & ids) <= 1 for ids in idx.padrao_por_pilar.values())  # por pilar
    ouro_ok = len(nc & idx.padrao) == 0 and len(nc & idx.ouro) <= 1               # no total
    if ouro_ok:
        return "ouro"
    return "padrao" if padrao_ok else "reprovado"


def pendencias_ate_proximo_nivel(nc, nivel, idx, requisitos):
    """
    Devolve (pendencias, opcoes):
      pendencias = lista de requisitos a corrigir (escolhendo os mais baratos quando ha escolha)
      opcoes     = [(grupo, quantos, candidatos)] quando o produtor pode escolher QUAIS corrigir
                   (ex.: 2 erros no mesmo pilar: basta corrigir 1 dos 2)
    """
    ordem = lambda r: (requisitos[r]["custo"], r)  # mais barato primeiro; desempate por id
    if nivel == "ouro":
        return [], []
    if nivel == "reprovado":                        # alvo: Padrao -> sobrar 1 erro por pilar
        pend, opcoes = [], []
        for pilar in sorted(idx.padrao_por_pilar):
            erros = sorted(nc & idx.padrao_por_pilar[pilar], key=ordem)
            excesso = len(erros) - 1
            if excesso > 0:
                pend += erros[:excesso]
                opcoes.append((pilar, excesso, erros))
        return pend, opcoes
    erros_p = sorted(nc & idx.padrao, key=ordem)    # alvo: Ouro -> zerar o Padrao, sobrar 1 do Ouro
    erros_o = sorted(nc & idx.ouro, key=ordem)
    excesso = len(erros_o) - 1
    opcoes = [("Ouro", excesso, erros_o)] if excesso > 0 else []
    return erros_p + (erros_o[:excesso] if excesso > 0 else []), opcoes


def faixa(distancia):
    return str(distancia) if distancia < 4 else "4+"


def avaliar_produtor(nc, idx, requisitos):
    nivel = nivel_atual(nc, idx)
    pend, opcoes = pendencias_ate_proximo_nivel(nc, nivel, idx, requisitos)
    return {
        "nivel": nivel,
        "proximo": NIVEL_SEGUINTE[nivel],
        "nao_conformes": sorted(nc),
        "erros_padrao": len(nc & idx.padrao),
        "erros_ouro": len(nc & idx.ouro),
        "erros_por_pilar": {p: len(nc & ids) for p, ids in idx.padrao_por_pilar.items()},
        "distancia": len(pend),
        "faixa": faixa(len(pend)),
        "pendencias": pend,
        "opcoes": opcoes,
        "custo": sum(requisitos[r]["custo"] for r in pend),
    }


def retorno_financeiro(res, volume_dia, bonus, dias_mes):
    """
    Ganho mensal = (bonus do nivel-alvo - bonus do nivel atual) x litros por mes.
    Payback = custo de corrigir / ganho mensal (em meses). Supoe que a correcao leva a promocao;
    a visita sozinha nao garante isso.
    """
    if res["proximo"] is None or not volume_dia:
        return None, None
    ganho_litro = bonus[res["proximo"]] - bonus[res["nivel"]]
    ganho_mes = ganho_litro * volume_dia * dias_mes
    if ganho_mes <= 0:
        return None, None
    return ganho_mes, res["custo"] / ganho_mes


def classificar_todos(dados):
    """Roda o calculo para todos os produtores avaliados. Devolve ({produtor_id: resultado}, indices)."""
    idx = Indices(dados["requisitos"])
    resultados = {}
    for pid, av in dados["avaliacoes"].items():
        nc = {rid for rid, c in av["respostas"].items() if c == "N"}
        res = avaliar_produtor(nc, idx, dados["requisitos"])
        res["data_visita"] = av["data"]
        vol = dados["volumes"].get(pid)
        res["volume_dia"] = vol
        res["ganho_mes"], res["payback_meses"] = retorno_financeiro(res, vol, dados["bonus"], dados["dias_mes"])
        resultados[pid] = res
    return resultados, idx


def distribuicao(resultados):
    """Quantos produtores ha a 0, 1, 2, 3 e 4+ de distancia (e de qual nivel eles sao)."""
    d = {f: {"total": 0, "reprovado": 0, "padrao": 0, "ouro": 0} for f in ("0", "1", "2", "3", "4+")}
    for r in resultados.values():
        d[r["faixa"]]["total"] += 1
        d[r["faixa"]][r["nivel"]] += 1
    return d


def prioridade_visitas(resultados, produtores, n=12):
    """Duas listas de n produtores: os mais PERTO de subir e, entre os demais, os que se PAGAM mais rapido."""
    candidatos = [(pid, r) for pid, r in resultados.items()
                  if r["proximo"] and produtores[pid]["situacao"] == "ativo"]
    sem = float("inf")  # sem volume cadastrado: vai para o fim do empate
    perto = sorted(candidatos, key=lambda x: (x[1]["distancia"], x[1]["payback_meses"] if x[1]["payback_meses"] is not None else sem,
                                              x[1]["custo"], x[0]))[:n]
    escolhidos = {pid for pid, _ in perto}   # a 2a lista nao repete os da 1a: sao os PROXIMOS que se pagam rapido
    rapido = sorted([c for c in candidatos if c[1]["payback_meses"] is not None and c[0] not in escolhidos],
                    key=lambda x: (x[1]["payback_meses"], x[0]))[:n]
    return perto, rapido
