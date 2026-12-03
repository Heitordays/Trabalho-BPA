# Projeto 4 — Quem está perto de subir de nível?

Aplicativo de análise de dados para apoiar a priorização de visitas técnicas em produtores de leite participantes do programa de **Boas Práticas Agropecuárias (BPA)**.

O sistema processa os arquivos CSV da base, trata inconsistências, classifica os produtores conforme as regras do BPA, calcula a distância até o próximo nível e gera um painel HTML interativo. A versão atual também inclui uma consulta de **total financeiro estimado por produtor**.

---

## Funcionalidades

- Importação e tratamento dos arquivos CSV da base.
- Consideração da visita mais recente de cada produtor.
- Identificação das não conformidades por produtor.
- Classificação nos níveis **Sem nível**, **Padrão** e **Ouro**.
- Cálculo da quantidade de pendências necessárias para alcançar o próximo nível.
- Priorização dos produtores para as visitas técnicas.
- Estimativa do custo de correção e do tempo de retorno do investimento (*payback*).
- Painel HTML com indicadores, listas de prioridade e consulta individual de produtores.
- Simulação do bônus financeiro de um produtor em diferentes períodos: **1, 3, 6 ou 12 meses**.
- Comparação do bônus estimado no nível atual com os cenários Sem nível, Padrão e Ouro.

## Tecnologias utilizadas

- **Python 3**
- **HTML**
- **CSS**
- **JavaScript**
- Arquivos **CSV** para entrada e saída de dados.

O processamento em Python utiliza apenas módulos da biblioteca padrão. Não é necessário instalar pacotes externos para executar o projeto.

---

## Estrutura do projeto

```text
bpa faculdade/
├── Base de dados/
│   ├── avaliacoes_bpa.csv
│   ├── requisitos_bpa.csv
│   ├── niveis_bpa_bonus.csv
│   ├── produtores.csv
│   ├── fazendas.csv
│   └── parametros.csv
│
├── py+html/
│   ├── main.py
│   ├── limpeza.py
│   ├── bpa.py
│   ├── painel.py
│   ├── testes.py
│   └── saida/
│       ├── painel.html
│       ├── resultado_produtores.csv
│       ├── nao_conformidades.csv
│       ├── distribuicao_distancia.csv
│       ├── prioridade_visitas.csv
│       ├── fora_da_classificacao.csv
│       └── dados_tratados/
│
├── README.md
├── fluxograma.png
└── pitch_roteiro.md
```

## Arquivos de entrada

| Arquivo | Finalidade | Obrigatório |
|---|---|---|
| `avaliacoes_bpa.csv` | Respostas (S/N) dos requisitos nas visitas dos produtores. | Sim |
| `requisitos_bpa.csv` | Nível, pilar, descrição e custo de correção dos requisitos. | Sim |
| `niveis_bpa_bonus.csv` | Valor do bônus por litro de cada nível. | Sim |
| `produtores.csv` | Identificação, nome, município e situação do produtor. | Sim |
| `fazendas.csv` | Volume diário de leite utilizado nos cálculos financeiros. | Não |
| `parametros.csv` | Quantidade de dias considerada no mês de referência. | Não |

Os quatro primeiros arquivos são suficientes para o núcleo da classificação. `fazendas.csv` e `parametros.csv` são necessários para os cálculos de bônus e retorno financeiro.

---

## Como executar

### 1. Pré-requisitos

- Python 3 instalado.
- Todos os arquivos da pasta `Base de dados` disponíveis.
- Projeto extraído em uma pasta do computador.

Para verificar se o Python está instalado:

```bash
python --version
```

### 2. Abrir o terminal na pasta correta

Abra o terminal dentro da pasta `py+html`, onde está o arquivo `main.py`.

No Windows, também é possível navegar até a pasta pelo Explorador de Arquivos, clicar na barra de endereço, digitar `cmd` e pressionar Enter.

### 3. Executar os testes

```bash
python testes.py
```

A suíte de testes verifica as regras de limpeza e classificação implementadas no projeto.

### 4. Processar os dados e gerar o painel

Ainda dentro da pasta `py+html`, execute:

```bash
python main.py --dados "../Base de dados"
```

O programa processa os CSVs e grava os arquivos gerados na pasta `saida`.

### 5. Abrir o painel

Após a execução, abra:

```text
saida/painel.html
```

O arquivo pode ser aberto diretamente em um navegador, sem precisar iniciar um servidor local.

> **Importante:** sempre que os arquivos CSV forem alterados, execute novamente `main.py` para atualizar os resultados e o painel.

---

## Como funciona a classificação

### Nível Padrão

O produtor pode ter, no máximo, **1 erro por pilar** entre os requisitos do nível Padrão.

### Nível Ouro

Para alcançar o Ouro, o produtor precisa:

- Não apresentar erros nos requisitos do Padrão.
- Ter, no máximo, **1 erro no total** entre os requisitos exclusivos do Ouro.

### Distância até o próximo nível

A distância representa quantas pendências precisam ser resolvidas para que o produtor alcance o próximo nível, respeitando as regras de cada pilar.

- **Sem nível → Padrão:** são consideradas as pendências excedentes ao limite permitido em cada pilar.
- **Padrão → Ouro:** são considerados os erros do Padrão e as pendências excedentes nos requisitos exclusivos do Ouro.
- **Ouro:** distância igual a zero, pois já representa o nível máximo.

Quando há mais de uma possibilidade de correção, o sistema considera os itens de menor custo.

---

## Priorização das visitas

O sistema gera listas para apoiar a decisão sobre quais produtores devem receber as visitas técnicas.

A priorização considera:

1. Situação ativa do produtor.
2. Menor quantidade de pendências para subir de nível.
3. Em caso de empate, menor tempo estimado de retorno financeiro.

A visita técnica, por si só, não garante a promoção do produtor. Para alcançar o próximo nível, ele precisa corrigir as pendências identificadas.

---

## Consulta financeira por produtor

Na seção **Total financeiro do produtor**, o usuário pode selecionar um produtor e um período de:

- 1 mês;
- 3 meses;
- 6 meses;
- 1 ano.

O painel apresenta o bônus estimado no nível atual e compara esse valor com os cenários Sem nível, Padrão e Ouro.

### Fórmula

```text
Total estimado = litros por dia × dias por mês × meses × bônus por litro
```

A diferença entre o cenário simulado e o nível atual indica quanto o bônus aumentaria ou diminuiria no período.

**Exemplo ilustrativo:** considerando 500 litros por dia, 30 dias por mês e os bônus de R$ 0,00 (Sem nível), R$ 0,04 (Padrão) e R$ 0,10 (Ouro):

| Nível | Bônus estimado em 1 mês | Bônus estimado em 1 ano |
|---|---:|---:|
| Sem nível | R$ 0,00 | R$ 0,00 |
| Padrão | R$ 600,00 | R$ 7.200,00 |
| Ouro | R$ 1.500,00 | R$ 18.000,00 |

Os valores são estimativas de bônus BPA, não representam o faturamento total da venda do leite. O cálculo considera volume constante durante o período e não desconta custos de produção.

---

## Arquivos gerados

| Arquivo | Conteúdo |
|---|---|
| `painel.html` | Painel interativo com indicadores, prioridades, consulta por produtor e simulação financeira. |
| `resultado_produtores.csv` | Classificação, erros, distância, pendências e dados de retorno por produtor. |
| `nao_conformidades.csv` | Requisitos não conformes identificados por produtor. |
| `distribuicao_distancia.csv` | Quantidade de produtores por faixa de distância. |
| `prioridade_visitas.csv` | Listas de prioridade para as visitas técnicas. |
| `fora_da_classificacao.csv` | Produtores sem avaliação ou com avaliação incompleta. |
| `dados_tratados/` | Arquivos CSV após o processo de limpeza. |

---

## Decisões adotadas no tratamento dos dados

- É considerada somente a visita mais recente de cada produtor.
- Quando há conflito entre respostas `S` e `N` para o mesmo requisito na mesma visita, é adotado `N`, por ser o critério mais conservador.
- CPF e telefone não são incluídos nos arquivos tratados.
- Produtores sem avaliação ou com avaliação incompleta ficam fora da classificação e são registrados em `fora_da_classificacao.csv`.

## Limitações das estimativas

- O cálculo financeiro depende do volume diário registrado em `fazendas.csv`.
- O cálculo utiliza os dias do mês definidos em `parametros.csv` (na base analisada, 30 dias).
- A projeção considera volume constante durante todo o período.
- O cálculo não inclui custos de produção, variações de volume ou alterações futuras nas regras de bônus.
- Nomes abreviados na base permanecem abreviados; o sistema não tem como recuperar informações que não estão nos arquivos de origem.

## Privacidade dos dados

Os arquivos podem conter nomes, códigos e informações operacionais de produtores. Antes de publicar o painel na internet ou compartilhar seu endereço publicamente, confirme se existe autorização para divulgar esses dados. Se necessário, gere uma versão anonimizada para apresentação.

---

## Equipe

Projeto desenvolvido como parte do **Projeto 4 — Ciência da Computação, Centro Universitário UNA (Betim)**.
