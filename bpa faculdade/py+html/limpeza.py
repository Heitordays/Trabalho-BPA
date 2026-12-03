"""
limpeza.py - Etapa 1 do Projeto 4: organizar e limpar os CSVs.

Le os arquivos originais (separador ';', UTF-8), corrige/descarta o que esta
errado e registra TUDO o que foi feito em um relatorio de limpeza.

Arquivos usados:
    avaliacoes_bpa.csv, requisitos_bpa.csv, niveis_bpa_bonus.csv, produtores.csv
    (opcionais, so para o bonus financeiro: fazendas.csv e parametros.csv)

Defeitos tratados (todos contados no relatorio_limpeza.csv):
    1. Visitas repetidas/antigas: produtor com mais de uma visita -> fica so a mais recente.
    2. Linhas duplicadas (mesma avaliacao repetida).
    3. Datas invalidas e valores de conformidade invalidos (diferentes de S/N).
    4. Referencias inexistentes (requisito ou produtor que nao esta no cadastro).
    5. Texto inconsistente (municipio com maiusculas/minusculas misturadas; CPF em 2 formatos).
    + Avaliacao incompleta (produtor sem os 35 requisitos na visita mais recente).
"""
import csv
import os
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime

CONFORME = {"S": "S", "SIM": "S", "1": "S", "TRUE": "S",
            "N": "N", "NAO": "N", "0": "N", "FALSE": "N"}


# ----------------------------------------------------------------- utilidades
class Relatorio:
    """Guarda o que foi encontrado e o que foi feito, para auditoria."""

    def __init__(self):
        self.itens = []  # (arquivo, defeito, quantidade, acao)

    def add(self, arquivo, defeito, qtd, acao):
        if qtd:
            self.itens.append((arquivo, defeito, qtd, acao))


def ler_csv(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        leitor = csv.DictReader(f, delimiter=";")
        linhas = []
        for linha in leitor:
            linhas.append({k.strip(): (v or "").strip()
                           for k, v in linha.items() if k is not None and isinstance(v, (str, type(None)))})
        return linhas


def sem_acento(txt):
    return "".join(c for c in unicodedata.normalize("NFKD", txt) if not unicodedata.combining(c))


def parse_data(txt):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(txt, fmt).date()
        except ValueError:
            pass
    return None


def parse_num(txt):
    try:
        return float(txt.replace(",", "."))
    except ValueError:
        return None


PARTICULAS = {"de", "da", "do", "dos", "das", "e"}


def normalizar_caixa(nome):
    """'MARLENE PEREIRA OLIVEIRA' -> 'Marlene Pereira Oliveira' (so mexe se estiver todo em maiuscula ou minuscula)."""
    if nome and (nome.isupper() or nome.islower()):
        partes = nome.lower().split(" ")
        return " ".join(p if (i > 0 and p in PARTICULAS) else p.capitalize() for i, p in enumerate(partes))
    return nome


def unificar_texto(valores):
    """'betim', 'BETIM' e 'Betim' viram a grafia mais frequente. Devolve {original: canonico}."""
    grupos = defaultdict(Counter)
    for v in valores:
        grupos[sem_acento(v).casefold()][v] += 1
    canonico = {chave: cont.most_common(1)[0][0] for chave, cont in grupos.items()}
    return {v: canonico[sem_acento(v).casefold()] for v in set(valores)}


# ------------------------------------------------------------ tabela a tabela
def limpar_requisitos(linhas, rel):
    reqs, invalidos, dup = {}, 0, 0
    for l in linhas:
        rid = l.get("requisito_id", "").upper()
        nivel = sem_acento(l.get("nivel", "")).upper()
        custo = parse_num(l.get("custo_correcao_reais", ""))
        pilar = l.get("pilar", "")
        if not rid or nivel not in ("PADRAO", "OURO") or not pilar or custo is None or custo < 0:
            invalidos += 1
            continue
        if rid in reqs:
            dup += 1
            continue
        reqs[rid] = {"nivel": nivel, "pilar": pilar, "descricao": l.get("descricao", ""), "custo": custo}
    rel.add("requisitos_bpa.csv", "Linha invalida (nivel, pilar ou custo)", invalidos, "descartada")
    rel.add("requisitos_bpa.csv", "requisito_id duplicado", dup, "mantida a primeira")
    return reqs


def limpar_niveis(linhas, rel):
    bonus, invalidos = {}, 0
    for l in linhas:
        nivel = sem_acento(l.get("nivel", "")).lower()
        valor = parse_num(l.get("bonus_reais_por_litro", ""))
        if not nivel or valor is None:
            invalidos += 1
            continue
        bonus[nivel] = valor
    rel.add("niveis_bpa_bonus.csv", "Linha invalida", invalidos, "descartada")
    for nivel in ("reprovado", "padrao", "ouro"):
        bonus.setdefault(nivel, 0.0)
    return bonus


def limpar_produtores(linhas, rel):
    municipios = unificar_texto([l.get("municipio", "") for l in linhas if l.get("municipio")])
    prods, dup, mun_corrigidos, cpf_pontuado, cpf_limpo, nomes_corrigidos, nomes_caixa = {}, 0, 0, 0, 0, 0, 0
    for l in linhas:
        pid = l.get("produtor_id", "").upper()
        if not pid:
            continue
        if pid in prods:
            dup += 1
            continue
        mun = l.get("municipio", "")
        novo = municipios.get(mun, mun)
        mun_corrigidos += novo != mun
        cpf = l.get("cpf", "")
        if "." in cpf or "-" in cpf:
            cpf_pontuado += 1
        elif cpf:
            cpf_limpo += 1
        nome = " ".join(l.get("nome", "").split())  # tira espacos duplicados
        nomes_corrigidos += nome != l.get("nome", "")
        nome_final = normalizar_caixa(nome)
        nomes_caixa += nome_final != nome
        nome = nome_final
        prods[pid] = {"nome": nome, "municipio": novo,
                      "situacao": sem_acento(l.get("situacao", "")).lower() or "desconhecida"}
    rel.add("produtores.csv", "produtor_id duplicado", dup, "mantido o primeiro")
    rel.add("produtores.csv", "Municipio com maiusculas/minusculas diferentes", mun_corrigidos,
            "padronizado para a grafia mais frequente")
    rel.add("produtores.csv", "Nome com espacos duplicados", nomes_corrigidos, "espacos extras removidos")
    rel.add("produtores.csv", "Nome todo em maiuscula ou minuscula", nomes_caixa, "padronizado (Primeira Letra Maiuscula)")
    if cpf_pontuado and cpf_limpo:
        rel.add("produtores.csv", "CPF em dois formatos (com e sem pontuacao)", cpf_pontuado + cpf_limpo,
                "CPF e telefone NAO entram no arquivo tratado (nao sao necessarios; protecao de dados/LGPD)")
    return prods


def limpar_avaliacoes(linhas, requisitos, produtores, rel):
    arq = "avaliacoes_bpa.csv"
    conf_inv = data_inv = dup = req_orf = prod_orf = 0
    vistos, validas = set(), []
    for l in linhas:
        pid = l.get("produtor_id", "").upper()
        rid = l.get("requisito_id", "").upper()
        c = CONFORME.get(sem_acento(l.get("conforme", "")).upper())
        d = parse_data(l.get("data_visita", ""))
        if c is None:
            conf_inv += 1
            continue
        if d is None:
            data_inv += 1
            continue
        chave = (l.get("avaliacao_id", ""), d, pid, rid, c)
        if chave in vistos:
            dup += 1
            continue
        vistos.add(chave)
        if rid not in requisitos:
            req_orf += 1
            continue
        if pid not in produtores:
            prod_orf += 1
            continue
        validas.append((l.get("avaliacao_id", ""), d, pid, rid, c))
    rel.add(arq, "Valor de 'conforme' diferente de S/N", conf_inv, "linha descartada")
    rel.add(arq, "Data de visita invalida", data_inv, "linha descartada")
    rel.add(arq, "Linha duplicada", dup, "mantida uma so")
    rel.add(arq, "requisito_id que nao existe em requisitos_bpa.csv", req_orf, "linha descartada")
    rel.add(arq, "produtor_id que nao existe em produtores.csv", prod_orf, "linha descartada")

    # DEFEITO PRINCIPAL: o mesmo produtor avaliado em mais de uma visita -> so a mais recente vale
    ultima = {}
    for _, d, pid, _, _ in validas:
        if pid not in ultima or d > ultima[pid]:
            ultima[pid] = d
    mantidas = [a for a in validas if a[1] == ultima[a[2]]]
    antigas = [a for a in validas if a[1] != ultima[a[2]]]
    rel.add(arq, "Produtor com mais de uma visita (so a mais recente vale)",
            len({a[2] for a in antigas}), "removidas %d linhas de visitas antigas" % len(antigas))

    # dentro da visita mais recente: o mesmo requisito avaliado duas vezes
    respostas, ids, conflitos, repetidas = defaultdict(dict), {}, 0, 0
    for aid, d, pid, rid, c in mantidas:
        atual = respostas[pid].get(rid)
        if atual is None:
            respostas[pid][rid] = c
            ids[(pid, rid)] = aid
        elif atual != c:
            respostas[pid][rid] = "N"  # conflito: assume o pior caso (conservador)
            conflitos += 1
        else:
            repetidas += 1
    rel.add(arq, "Mesmo requisito repetido na mesma visita", repetidas, "mantido um so")
    rel.add(arq, "Mesmo requisito com S e N na mesma visita", conflitos, "assumido N (caso conservador)")

    # avaliacao incompleta: faltam requisitos -> nao da para classificar com seguranca
    avaliacoes, incompletos = {}, {}
    todos = set(requisitos)
    for pid, resp in respostas.items():
        faltam = todos - set(resp)
        if faltam:
            incompletos[pid] = sorted(faltam)
        else:
            avaliacoes[pid] = {"data": ultima[pid], "respostas": resp}
    rel.add(arq, "Produtor sem todos os requisitos na ultima visita", len(incompletos),
            "fora da classificacao (listado a parte)")
    return avaliacoes, incompletos, ids


def limpar_volumes(linhas, produtores, rel):
    """Volume medio diario (L) por produtor = soma das fazendas dele. Usado so no bonus."""
    vol, vistos, orfas, invalidas, dup = defaultdict(float), set(), 0, 0, 0
    for l in linhas:
        fid = l.get("fazenda_id", "")
        pid = l.get("produtor_id", "").upper()
        v = parse_num(l.get("volume_medio_dia_litros", ""))
        if fid in vistos:
            dup += 1
            continue
        vistos.add(fid)
        if v is None or v <= 0:
            invalidas += 1
            continue
        if pid not in produtores:
            orfas += 1
            continue
        vol[pid] += v
    rel.add("fazendas.csv", "fazenda_id duplicado", dup, "mantida a primeira")
    rel.add("fazendas.csv", "Volume vazio, invalido ou <= 0", invalidas, "fazenda ignorada")
    rel.add("fazendas.csv", "produtor_id que nao existe em produtores.csv", orfas, "fazenda ignorada")
    return dict(vol)


# ------------------------------------------------------------------ orquestra
def carregar_e_limpar(pasta):
    """Le a pasta de CSVs, limpa e devolve tudo pronto para o algoritmo."""
    rel = Relatorio()
    caminho = lambda nome: os.path.join(pasta, nome)
    requisitos = limpar_requisitos(ler_csv(caminho("requisitos_bpa.csv")), rel)
    bonus = limpar_niveis(ler_csv(caminho("niveis_bpa_bonus.csv")), rel)
    produtores = limpar_produtores(ler_csv(caminho("produtores.csv")), rel)
    avaliacoes, incompletos, ids = limpar_avaliacoes(
        ler_csv(caminho("avaliacoes_bpa.csv")), requisitos, produtores, rel)

    volumes, dias_mes = {}, 30
    if os.path.exists(caminho("fazendas.csv")):
        volumes = limpar_volumes(ler_csv(caminho("fazendas.csv")), produtores, rel)
    if os.path.exists(caminho("parametros.csv")):
        for l in ler_csv(caminho("parametros.csv")):
            if l.get("parametro") == "dias_no_mes_referencia" and parse_num(l.get("valor", "")):
                dias_mes = int(parse_num(l["valor"]))

    sem_aval = [p for p in produtores if p not in avaliacoes and p not in incompletos]
    rel.add("produtores.csv", "Produtor cadastrado sem nenhuma avaliacao valida", len(sem_aval),
            "fora da classificacao (listado a parte)")
    return {"requisitos": requisitos, "bonus": bonus, "produtores": produtores,
            "avaliacoes": avaliacoes, "incompletos": incompletos, "sem_avaliacao": sem_aval,
            "volumes": volumes, "dias_mes": dias_mes, "ids": ids, "relatorio": rel}


def gravar_tratados(dados, pasta):
    """Salva os CSVs limpos (e o relatorio de limpeza) em 'pasta'."""
    os.makedirs(pasta, exist_ok=True)

    def escrever(nome, cabecalho, linhas):
        with open(os.path.join(pasta, nome), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(cabecalho)
            w.writerows(linhas)

    escrever("requisitos_tratados.csv", ["requisito_id", "nivel", "pilar", "descricao", "custo_correcao_reais"],
             [[r, v["nivel"], v["pilar"], v["descricao"], v["custo"]] for r, v in sorted(dados["requisitos"].items())])
    escrever("niveis_tratados.csv", ["nivel", "bonus_reais_por_litro"], sorted(dados["bonus"].items()))
    escrever("produtores_tratados.csv", ["produtor_id", "nome", "municipio", "situacao"],
             [[p, v["nome"], v["municipio"], v["situacao"]] for p, v in sorted(dados["produtores"].items())])
    linhas = []
    for pid, av in sorted(dados["avaliacoes"].items()):
        for rid, c in sorted(av["respostas"].items()):
            linhas.append([dados["ids"][(pid, rid)], av["data"].isoformat(), pid, rid, c])
    escrever("avaliacoes_tratadas.csv", ["avaliacao_id", "data_visita", "produtor_id", "requisito_id", "conforme"], linhas)
    escrever("volumes_tratados.csv", ["produtor_id", "volume_medio_dia_litros"], sorted(dados["volumes"].items()))
    escrever("relatorio_limpeza.csv", ["arquivo", "defeito", "quantidade", "acao"], dados["relatorio"].itens)
