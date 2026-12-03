"""
testes.py - Testes do grupo (rode com:  python testes.py).

Usam um BPA de brinquedo para a resposta ser conferivel a mao:
  Padrao: pilar A = A1,A2,A3 | pilar B = B1,B2 | pilar C = C1,C2  (7 requisitos)
  Ouro  : O1,O2,O3,O4
Custos: A1=100, A2=200, A3=300, B1=50, B2=60, C1=70, C2=80, O1=10, O2=20, O3=30, O4=40
"""
import unittest
from datetime import date

import bpa
import limpeza

CUSTOS = dict(A1=100, A2=200, A3=300, B1=50, B2=60, C1=70, C2=80, O1=10, O2=20, O3=30, O4=40)
REQ = {r: {"nivel": "OURO" if r.startswith("O") else "PADRAO", "pilar": "Ouro" if r.startswith("O") else r[0],
           "descricao": r, "custo": c} for r, c in CUSTOS.items()}
IDX = bpa.Indices(REQ)


def avalia(*erros):
    return bpa.avaliar_produtor(set(erros), IDX, REQ)


class TestRegrasBPA(unittest.TestCase):
    def test_sem_erros_e_ouro(self):
        r = avalia()
        self.assertEqual((r["nivel"], r["distancia"], r["proximo"]), ("ouro", 0, None))

    def test_tres_erros_em_tres_pilares_passam_no_padrao(self):  # exemplo do professor
        r = avalia("A1", "B1", "C1")
        self.assertEqual(r["nivel"], "padrao")

    def test_dois_erros_no_mesmo_pilar_reprovam(self):  # exemplo do professor
        r = avalia("A1", "A2")
        self.assertEqual(r["nivel"], "reprovado")

    def test_contar_total_daria_resposta_errada(self):
        # 3 erros no total passam (1 por pilar), mas 2 erros no pilar A reprovam
        self.assertEqual(avalia("A1", "B1", "C1")["nivel"], "padrao")
        self.assertEqual(avalia("A1", "A2")["nivel"], "reprovado")

    def test_ouro_exige_zero_erro_no_padrao(self):
        self.assertEqual(avalia("A1")["nivel"], "padrao")  # 1 erro no padrao: nao e ouro

    def test_ouro_aceita_um_erro_do_ouro(self):
        self.assertEqual(avalia("O1")["nivel"], "ouro")

    def test_dois_erros_no_ouro_ficam_no_padrao(self):  # no ouro conta no total, nao por pilar
        self.assertEqual(avalia("O1", "O2")["nivel"], "padrao")

    def test_distancia_reprovado_um_pilar(self):
        r = avalia("A1", "A2", "A3")  # pilar A com 3 erros: precisa tirar 2, os mais baratos
        self.assertEqual((r["distancia"], r["pendencias"], r["custo"]), (2, ["A1", "A2"], 300))
        self.assertEqual(r["proximo"], "padrao")

    def test_distancia_reprovado_varios_pilares(self):
        r = avalia("A1", "A2", "B1", "B2", "C1")  # A: 2 erros (1 a corrigir), B: 2 (1 a corrigir), C: 1 ok
        self.assertEqual(r["distancia"], 2)
        self.assertEqual(r["pendencias"], ["A1", "B1"])

    def test_distancia_padrao_para_ouro(self):
        # corrige TODOS os erros do padrao (A1, B1) + sobra 1 erro do ouro (corrige O1, O2 e deixa O3)
        r = avalia("A1", "B1", "O1", "O2", "O3")
        self.assertEqual(r["nivel"], "padrao")
        self.assertEqual(sorted(r["pendencias"]), ["A1", "B1", "O1", "O2"])
        self.assertEqual(r["distancia"], 4)
        self.assertEqual(r["faixa"], "4+")

    def test_distancia_e_a_correta_apos_corrigir(self):
        # depois de corrigir exatamente as pendencias, o produtor realmente sobe
        for erros in (("A1", "A2", "A3", "B1", "B2"), ("A1", "B1", "O1", "O2", "O3"), ("A1", "A2", "C1", "C2", "O4")):
            r = avalia(*erros)
            depois = set(erros) - set(r["pendencias"])
            self.assertEqual(bpa.nivel_atual(depois, IDX), r["proximo"], erros)

    def test_faixas(self):
        self.assertEqual([bpa.faixa(i) for i in range(6)], ["0", "1", "2", "3", "4+", "4+"])

    def test_retorno_financeiro(self):
        r = avalia("A1", "B1")  # padrao -> ouro, custo 150
        ganho, payback = bpa.retorno_financeiro(r, 100, {"padrao": 0.04, "ouro": 0.10, "reprovado": 0}, 30)
        self.assertAlmostEqual(ganho, 0.06 * 100 * 30)        # R$ 180 por mes
        self.assertAlmostEqual(payback, 150 / 180)
        self.assertEqual(bpa.retorno_financeiro(avalia(), 100, {}, 30), (None, None))  # ouro: sem proximo


class TestLimpeza(unittest.TestCase):
    def setUp(self):
        self.rel = limpeza.Relatorio()
        self.prods = {"P1": {}, "P2": {}}
        self.reqs = {"R1": {}, "R2": {}}

    def avaliacoes(self, linhas):
        cab = ("avaliacao_id", "data_visita", "produtor_id", "requisito_id", "conforme")
        return limpeza.limpar_avaliacoes([dict(zip(cab, l)) for l in linhas], self.reqs, self.prods, self.rel)

    def test_fica_so_a_visita_mais_recente(self):
        av, inc, _ = self.avaliacoes([
            ("1", "2025-05-01", "P1", "R1", "N"), ("2", "2025-05-01", "P1", "R2", "N"),   # antiga
            ("3", "2026-04-01", "P1", "R1", "S"), ("4", "2026-04-01", "P1", "R2", "S")])  # recente
        self.assertEqual(av["P1"]["respostas"], {"R1": "S", "R2": "S"})
        self.assertEqual(av["P1"]["data"], date(2026, 4, 1))

    def test_descarta_conforme_e_data_invalidos_e_referencias_inexistentes(self):
        av, inc, _ = self.avaliacoes([
            ("1", "2026-04-01", "P1", "R1", "talvez"),     # conforme invalido
            ("2", "31/02/2026", "P1", "R2", "S"),          # data impossivel
            ("3", "2026-04-01", "P9", "R1", "S"),          # produtor inexistente
            ("4", "2026-04-01", "P2", "R9", "S"),          # requisito inexistente
            ("5", "2026-04-01", "P2", "R1", "S"), ("6", "2026-04-01", "P2", "R2", "N")])
        self.assertEqual(list(av), ["P2"])

    def test_linha_duplicada_conta_uma_vez(self):
        av, _, _ = self.avaliacoes([("1", "2026-04-01", "P1", "R1", "N"), ("1", "2026-04-01", "P1", "R1", "N"),
                                    ("2", "2026-04-01", "P1", "R2", "S")])
        self.assertEqual(av["P1"]["respostas"], {"R1": "N", "R2": "S"})

    def test_conflito_na_mesma_visita_assume_n(self):
        av, _, _ = self.avaliacoes([("1", "2026-04-01", "P1", "R1", "S"), ("2", "2026-04-01", "P1", "R1", "N"),
                                    ("3", "2026-04-01", "P1", "R2", "S")])
        self.assertEqual(av["P1"]["respostas"]["R1"], "N")

    def test_avaliacao_incompleta_fica_fora(self):
        av, inc, _ = self.avaliacoes([("1", "2026-04-01", "P1", "R1", "S")])
        self.assertEqual((av, inc), ({}, {"P1": ["R2"]}))

    def test_aceita_sim_nao_e_datas_brasileiras(self):
        av, _, _ = self.avaliacoes([("1", "15/04/2026", "P1", "R1", "Sim"), ("2", "15/04/2026", "P1", "R2", "Não")])
        self.assertEqual(av["P1"]["respostas"], {"R1": "S", "R2": "N"})

    def test_municipio_com_grafias_diferentes(self):
        linhas = [{"produtor_id": "P%d" % i, "municipio": m, "situacao": "ativo"}
                  for i, m in enumerate(["Betim", "Betim", "BETIM", "betim"])]
        p = limpeza.limpar_produtores(linhas, self.rel)
        self.assertEqual({v["municipio"] for v in p.values()}, {"Betim"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
