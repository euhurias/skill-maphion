---
name: mapas-de-estudo
description: Cria PDF de mapas de estudo para concurso, um assunto por página A4, no visual colorido do Mapa da Vaga (conceito-chave, síntese, pegadinha, passo mental, revisão em 1, 7 e 21 dias). Use sempre que o pedido for mapa, mapa mental, mapa de estudo, resumo visual ou "no padrão dos meus mapas" para uma disciplina, tópico de edital ou concurso (ANPD, Receita Federal, Bacen, SimPIAUÍ/Copese e outros), mesmo que a palavra skill não apareça. Não use para caderno de questões, discursivas ou apostila longa.
---

# Mapas de estudo

Gera um PDF com capa, índice e um mapa por página. Você escreve o conteúdo em um arquivo de texto; o script cuida do visual.

## Passos

1. **Defina os assuntos.** Leia o edital que a pessoa enviou ou busque o oficial. Siga os tópicos dele e cubra só o que foi pedido. Se ela já tem mapas de parte do edital, faça os que faltam. Assunto grande vira mais de um mapa: cada página deve tratar de uma ideia que caiba em uma revisão curta.
2. **Confira o que muda.** Lei, prazo, valor e percentual saem da fonte oficial vigente, não da memória. Um número errado em um mapa é decorado errado.
3. **Escreva `mapas.txt`** no formato abaixo. O arquivo `references/exemplo.txt` traz mapas prontos, do tamanho certo.
4. **Gere o PDF** (o caminho é o da pasta desta skill):
   `python3 <pasta-da-skill>/scripts/gera_mapas.py mapas.txt "Mapas ANPD Redes.pdf"`
   O script para e diz o que corrigir se faltar campo ou se o texto não couber na página.
5. **Olhe as páginas** antes de entregar: `pdftoppm -r 60 -png arquivo.pdf pagina`. Refaça as contas dos exemplos.
6. **Entregue o PDF** e diga em uma linha o que não foi conferido.

## Formato do arquivo

```
CAPA: Mapas ▪ ANPD 2027
SUB: Tecnologia da Informação
FAIXA: ANPD 2027 ▪ TI
INTRO: Uma ou duas frases sobre o que o material cobre.
## Nome da disciplina ou do tópico do edital
@ Título do mapa | Subtítulo curto
C: conceito-chave, com **negrito** no que se decora
F: passo 1 > passo 2 > passo 3
I: ideia central, a frase que fica na cabeça
K: Título do quadro :: item ; item ; item
K: (são exatamente 4 linhas K por mapa)
S: palavra > palavra > palavra
E: exemplo concreto, de preferência com conta ou caso
P: afirmação errada, como a banca escreveria || correção
M: pergunta? ; pergunta? ; pergunta? ; pergunta?
L: termo = definição ; termo = definição ; termo = definição ; termo = definição
X: lembrete. ; lembrete. ; lembrete.
```

`##` abre um bloco e `@` abre um mapa. Separe itens com espaço, ponto e vírgula, espaço. Todos os campos são obrigatórios. `F` e `S` têm 3 partes.

## Tamanho

A letra é grande para ler no celular e no papel. Por isso o texto precisa ser curto:

- C: até 25 palavras. I: até 18. E: até 22. P: até 12 na afirmação e 16 na correção.
- K: 3 ou 4 itens, até 9 palavras cada. L: 4 linhas, até 6 palavras na definição.
- F e S: 1 a 3 palavras por parte. X: até 5 palavras por lembrete.

Se não couber, divida em dois mapas. Não diminua a letra.

## Conteúdo

- A pessoa revisa só por mapa e questão, então o mapa precisa trazer a regra e a exceção, não só o nome do assunto.
- A pegadinha deve ser um erro que a banca do concurso explora de verdade: troca de conceito, "sempre" e "somente", inversão de papéis, prazo trocado.
- No Cebraspe, escreva a afirmação como item de certo ou errado. Na FGV e na Copese, como alternativa tentadora.
- O passo mental são as perguntas que resolvem a questão, na ordem em que devem ser feitas.
- Use português simples e frases curtas. Sigla nova vem com o significado.
- O texto é autoral. Não copie trechos de apostila, livro ou prova.
- A FAIXA leva o nome do concurso.
