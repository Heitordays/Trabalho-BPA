# Roteiro do pitch — Projeto 4 (cerca de 4 minutos)

Divida entre os 4 integrantes. Cada bloco tem o que mostrar na tela e o que falar.
Cheque com o professor a duração máxima do pitch antes de gravar.

## 1. O problema (0:00–0:30) — Integrante 1
**Tela:** título do projeto.
**Fala:** "Uma cooperativa de leite paga um bônus por litro que depende do nível do produtor no BPA: zero sem nível, 4 centavos no Padrão e 10 centavos no Ouro. O técnico faz 12 visitas por mês. Quem ele deve visitar? Visitar quem está a uma pendência de subir gera dinheiro; visitar quem está a dez, não."

## 2. Os dados e a limpeza (0:30–1:15) — Integrante 2
**Tela:** tabela de arquivos usados e a tabela de defeitos (relatório, itens 2 e 3).
**Fala:** "Usamos 4 arquivos para o cálculo: avaliações, requisitos, níveis e produtores, mais fazendas e parâmetros só para a parte financeira. O principal defeito foram as visitas repetidas: 40 produtores tinham duas visitas, e em 253 de 1.400 resultados a resposta mudou. Ficamos só com a visita mais recente. Também padronizamos município e nomes, e deixamos o CPF de fora por proteção de dados."

## 3. A estrutura e a regra (1:15–2:30) — Integrante 3 (a parte que será defendida)
**Tela:** `fluxograma.png` e depois o trecho de `bpa.py` com `nc & idx.padrao_por_pilar[pilar]`.
**Fala:** "Cada produtor vira um conjunto de requisitos não conformes. Cada pilar tem um conjunto de requisitos do Padrão. Os erros do pilar são a interseção dos dois. Usamos dicionário para achar um requisito em tempo constante e conjunto para nunca contar a mesma pendência duas vezes. O Padrão conta por pilar, no máximo um erro em cada. O Ouro conta no total, com zero erro no Padrão e no máximo um dos 14. Três erros em três pilares passam; dois no mesmo pilar reprovam. Contar o total daria a resposta errada. A distância é quantas pendências precisam ser corrigidas para subir, e escolhemos as mais baratas."

## 4. Resultados e painel (2:30–3:40) — Integrante 4
**Tela:** `painel.html` (resumo, barras de distância, tabela das 12 visitas, busca de produtor).
**Fala:** "Classificamos 800 produtores: 47 no Ouro, 415 no Padrão e 338 sem nível. 242 estão a apenas uma pendência de subir. Corrigir essas pendências custa cerca de R$ 266 mil e geraria cerca de R$ 192 mil por mês de bônus, um retorno em cerca de 1,4 mês. Só os 12 mais próximos custam R$ 1.920 para corrigir e rendem cerca de R$ 14 mil por mês. Aqui o painel permite buscar qualquer produtor e ver exatamente o que falta corrigir."

## 5. Decisão e fechamento (3:40–4:00) — todos ou Integrante 1
**Fala:** "A decisão que o painel sustenta: usar as 12 visitas do mês nos produtores a uma pendência de subir, começando pelos de retorno mais rápido. Testamos o algoritmo com 20 testes automáticos e conferimos os níveis com uma segunda implementação independente. Obrigado."

## Dicas de gravação
- Grave a tela com a sua voz (Google Meet, Teams ou OBS) e suba como **não listado** no YouTube.
- Teste o link numa aba anônima antes de entregar.
- Ensaie uma vez com o painel aberto, para não procurar nada durante a gravação.
- Frase pronta se perguntarem por que dicionário e conjunto: "Porque achar e contar sem repetição é O(1), e o índice por pilar transforma a regra do Padrão em uma interseção."
