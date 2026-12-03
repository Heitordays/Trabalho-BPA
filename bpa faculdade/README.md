# Projeto 4 — Quem está perto de subir de nível?

## Como rodar
```
python main.py            # lê ./dados, gera ./saida (CSVs + painel.html)
python main.py --dados outra_pasta     # qualquer conjunto de CSVs no mesmo formato
python testes.py          # 20 testes do grupo
```
Só usa a biblioteca padrão do Python 3 (csv, collections, datetime). Abra `saida/painel.html` no navegador.

## Quais arquivos de dados usar
| Arquivo | Para quê | Obrigatório |
|---|---|---|
| `avaliacoes_bpa.csv` | Resultado (S/N) de cada requisito em cada visita | Sim |
| `requisitos_bpa.csv` | Nível (Padrão/Ouro), pilar e custo de correção dos 35 requisitos | Sim |
| `niveis_bpa_bonus.csv` | Bônus em R$ por litro de cada nível | Sim |
| `produtores.csv` | Nome, município e situação (ativo/inativo) | Sim |
| `fazendas.csv` | Volume de leite por dia (só para o bônus financeiro) | Opcional |
| `parametros.csv` | Dias do mês de referência (só para o bônus financeiro) | Opcional |

Os outros 12 arquivos da base não são necessários para esta pergunta.
**Atenção:** se o professor realmente limita a 4 arquivos, o núcleo (níveis e distância) usa exatamente 4;
`fazendas.csv` e `parametros.csv` só entram na parte financeira (bônus).

## Estruturas de dados (para defender no pitch)
| Estrutura | Onde | Por quê |
|---|---|---|
| `dict` (tabela hash) `requisitos[id]` | `limpeza.py` / `bpa.py` | Achar nível, pilar e custo de um requisito em O(1), sem varrer a lista |
| `dict` `avaliacoes[produtor]` | `limpeza.py` | Acesso direto às respostas de cada produtor |
| `set` de não conformes por produtor | `bpa.py` | Sem repetição: o mesmo requisito nunca conta duas vezes |
| `dict` de `set` `padrao_por_pilar[pilar]` (índice) | `bpa.py` | Erros do pilar = `len(nc & padrao_por_pilar[pilar])`, uma interseção |
| `set` `padrao` e `ouro` | `bpa.py` | Separa os dois níveis sem if em cada requisito |
| `list` ordenada | `bpa.py` | Ranking das visitas e escolha das pendências mais baratas |

Complexidade: percorre as avaliações uma vez, O(n) com n = linhas de avaliação (29.400); cada consulta é O(1).
Referências do professor: Ziviani (tabelas hash, conjuntos, índices) e Lambert (dicionários e conjuntos em Python).

## Regras implementadas
- **Padrão:** no máximo 1 erro por pilar entre os 21 requisitos do Padrão.
- **Ouro:** 0 erro no Padrão **e** no máximo 1 erro entre os 14 requisitos do Ouro (contagem total).
- **Distância:** reprovado → Padrão: soma por pilar de (erros − 1). Padrão → Ouro: todos os erros do Padrão + (erros do Ouro − 1).
  Quem já é Ouro tem distância 0. Quando há escolha de quais corrigir, usa as de menor custo.
- **Retorno:** (bônus do nível-alvo − bônus atual) × litros por dia × dias do mês; payback = custo ÷ ganho mensal.

## Decisões do grupo (devem entrar no relatório)
1. Só vale a **visita mais recente** de cada produtor (40 produtores tinham 2 visitas, e 253 de 1.400 resultados mudaram).
2. Em conflito S e N na mesma visita, assume-se **N** (caso conservador).
3. CPF e telefone **não** entram nos arquivos tratados (proteção de dados).
4. Produtores sem avaliação (45) ou com avaliação incompleta ficam fora da classificação e são listados em `fora_da_classificacao.csv`.
5. As 12 visitas são os produtores **ativos** mais perto de subir; empate resolvido pelo menor payback.

## Pontos a confirmar com o professor
- Quais são os "cinco defeitos" exatamente (o PDF não lista).
- O slide cita "produtor a nove pendências"; aqui o máximo é 10 (um produtor no Padrão indo para o Ouro).
- Quem já é Ouro: distância 0 (nível máximo)?
