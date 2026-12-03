"""
main.py - Projeto 4: Quem esta perto de subir de nivel?

Uso:
    python main.py                          (le os CSVs da pasta ./dados)
    python main.py --dados outra_pasta      (qualquer conjunto de CSVs no mesmo formato)

Fluxo: importar -> limpar/validar -> nao conformidades -> nivel atual -> distancia ->
       priorizacao -> arquivos de resultado + painel (saida/painel.html)
"""
import argparse
import csv
import os

import bpa
import limpeza
import painel


def escrever(caminho, cabecalho, linhas):
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(cabecalho)
        w.writerows(linhas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", default="dados")
    ap.add_argument("--saida", default="saida")
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)

    dados = limpeza.carregar_e_limpar(a.dados)                       # 1-2. importar e limpar
    limpeza.gravar_tratados(dados, os.path.join(a.saida, "dados_tratados"))
    resultados, idx = bpa.classificar_todos(dados)                   # 3-6. classificar e medir distancia
    dist = bpa.distribuicao(resultados)
    perto, rapido = bpa.prioridade_visitas(resultados, dados["produtores"])   # 7. priorizar
    req, prod = dados["requisitos"], dados["produtores"]

    # Nivel 1: quais requisitos cada produtor nao cumpre
    escrever(os.path.join(a.saida, "nao_conformidades.csv"),
             ["produtor_id", "requisito_id", "nivel_requisito", "pilar", "descricao", "custo_correcao_reais"],
             [[pid, rid, req[rid]["nivel"], req[rid]["pilar"], req[rid]["descricao"], req[rid]["custo"]]
              for pid, r in sorted(resultados.items()) for rid in r["nao_conformes"]])

    # Nivel 1 e 2: resumo por produtor
    cab = (["produtor_id", "nome", "municipio", "data_visita", "erros_padrao", "erros_ouro"]
           + ["erros_" + p for p in idx.pilares]
           + ["nivel_atual", "proximo_nivel", "distancia", "faixa", "pendencias_a_corrigir",
              "escolhas_possiveis", "custo_correcao", "volume_dia_litros", "bonus_extra_mes", "payback_meses"])
    linhas = []
    for pid, r in sorted(resultados.items()):
        esc = " | ".join(f"corrigir {q} de [{', '.join(c)}] ({g})" for g, q, c in r["opcoes"])
        linhas.append([pid, prod[pid]["nome"], prod[pid]["municipio"], r["data_visita"].isoformat(),
                       r["erros_padrao"], r["erros_ouro"]] + [r["erros_por_pilar"].get(p, 0) for p in idx.pilares]
                      + [r["nivel"], r["proximo"] or "", r["distancia"], r["faixa"], " ".join(r["pendencias"]), esc,
                         f"{r['custo']:.2f}", r["volume_dia"] or "",
                         f"{r['ganho_mes']:.2f}" if r["ganho_mes"] else "",
                         f"{r['payback_meses']:.2f}" if r["payback_meses"] else ""])
    escrever(os.path.join(a.saida, "resultado_produtores.csv"), cab, linhas)

    # Nivel 2: quantos produtores a 0, 1, 2, 3 e 4+
    escrever(os.path.join(a.saida, "distribuicao_distancia.csv"),
             ["faixa", "total", "sem_nivel", "padrao", "ouro"],
             [[f, v["total"], v["reprovado"], v["padrao"], v["ouro"]] for f, v in dist.items()])

    # Bonus: as 12 visitas
    escrever(os.path.join(a.saida, "prioridade_visitas.csv"),
             ["criterio", "posicao", "produtor_id", "nome", "nivel_atual", "distancia", "custo_correcao", "payback_meses"],
             [[crit, i, pid, prod[pid]["nome"], r["nivel"], r["distancia"], f"{r['custo']:.2f}",
               f"{r['payback_meses']:.2f}" if r["payback_meses"] else ""]
              for crit, lista in (("mais_perto", perto), ("paga_mais_rapido", rapido))
              for i, (pid, r) in enumerate(lista, 1)])

    # listas de quem ficou de fora da classificacao
    escrever(os.path.join(a.saida, "fora_da_classificacao.csv"), ["produtor_id", "motivo"],
             [[p, "avaliacao incompleta (faltam %d requisitos)" % len(f)] for p, f in sorted(dados["incompletos"].items())]
             + [[p, "sem avaliacao"] for p in sorted(dados["sem_avaliacao"])])

    painel.gerar_html(dados, resultados, dist, perto, rapido, os.path.join(a.saida, "painel.html"))

    print("Produtores classificados:", len(resultados), "| fora da classificacao:",
          len(dados["incompletos"]) + len(dados["sem_avaliacao"]))
    print("Niveis:", {n: sum(1 for r in resultados.values() if r["nivel"] == n) for n in ("reprovado", "padrao", "ouro")})
    print("Distancia (0,1,2,3,4+):", {f: v["total"] for f, v in dist.items()})
    print("Arquivos gerados em:", a.saida)


if __name__ == "__main__":
    main()
