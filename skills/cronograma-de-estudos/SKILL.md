---
name: cronograma-de-estudos
description: Monta e refaz cronograma de estudos para concurso em PDF, semana a semana, com as horas de cada dia, o peso das disciplinas, folgas e revisões em 1, 7 e 21 dias. Use quando o pedido for cronograma, plano ou planejamento de estudos, "organiza minha semana até a prova", "perdi uns dias, refaz" ou "dá tempo de estudar tudo?", mesmo que a palavra skill não apareça. Não use para agenda de trabalho ou de reuniões.
---

# Cronograma de estudos

Um script distribui o tempo. Você cuida do que entra: tópicos, horas e pesos. Não monte as datas de cabeça.

## Passos

1. **Junte os dados.** São quatro: data da prova, horas livres em cada dia da semana, tópicos do edital e o que já foi estudado. Pergunte de uma vez só o que faltar. Se a data não saiu, combine uma data provável e avise que é uma suposição.
2. **Escreva `plano.txt`** no formato abaixo. Veja `references/exemplo.txt`.
3. **Gere o PDF**, com o dia em que a pessoa começa:
   `python3 <pasta-da-skill>/scripts/cronograma.py plano.txt "Cronograma.pdf" 2027-01-04`
4. **Se não couber**, o script diz quantas horas faltam e o que ficou de fora. Mostre isso à pessoa e deixe que ela escolha: estudar mais horas, reduzir o tempo de alguns tópicos ou cortar os de menor peso. Não corte por conta própria.
5. **Olhe as páginas** antes de entregar.
6. **Entregue o PDF e o `plano.txt`.** Diga para guardar o `plano.txt`: é ele que permite refazer o cronograma depois.

## Quando a pessoa perde dias

Peça o `plano.txt` e pergunte o que ela já estudou e em que dia. Marque esses tópicos com `x` e rode o script com a data de hoje. O que não foi feito é redistribuído até a prova. Se um tópico ficou pela metade, troque as horas dele pelo que falta.

## Formato do arquivo

```
PROVA: 2027-03-14
HORAS: seg 2 ter 2 qua 2 qui 2 sex 1.5 sab 4 dom 0
FOLGA: 2027-02-08 2027-02-09
## Disciplina | peso
- Tópico a estudar | horas
x 2027-01-05 Tópico já estudado | horas
x 2027-01-05 2027-01-06 Estudado e revisado uma vez | horas
```

`FOLGA` é opcional. Na linha `x`, a primeira data é o estudo e as outras são as revisões feitas.

## Como definir horas e pesos

- **Peso:** pontos da disciplina na prova, ajustados pela dificuldade da pessoa. Se o edital traz número de questões e peso, multiplique os dois. Na dúvida, use de 1 a 3.
- **Horas do tópico:** já incluem a teoria e as primeiras questões. Um tópico comum leva de 2 a 4 horas; um grande, de 5 a 8. São estimativas: diga isso à pessoa.
- Divida tópico com mais de 8 horas. Escreva os tópicos na ordem em que devem ser estudados.

## O que o script faz

- Alterna as disciplinas de acordo com o peso, em blocos de até 1h30.
- Reserva 15 minutos para cada revisão de 1, 7 e 21 dias. Revisão atrasada vem primeiro, e duas atrasadas do mesmo assunto viram uma.
- Deixa os 7 dias antes da prova sem assunto novo.
- Preenche o tempo que sobra com questões das disciplinas já vistas, também pelo peso.
- Informa em que dia o assunto novo termina. Se terminar muito cedo, sugira dar mais horas aos tópicos difíceis.
