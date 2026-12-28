---
name: maphion-lei-seca
description: Transforma artigos de lei em PDF de treino para concurso, com o texto oficial vigente, explicação em português claro, lacunas para completar, itens de certo ou errado com troca de palavras e gabarito. Use quando o pedido falar em lei seca, decorar artigo, treinar ou revisar uma lei, a Constituição ou um regulamento, "complete o artigo" ou "troca de palavras", mesmo que a palavra skill não apareça. Não use para parecer jurídico nem para caso real de alguém.
---

# Lei seca

O texto da lei nunca sai da memória. Ele vem da fonte oficial, e o script compara cada trecho com ela antes de gerar o PDF.

## Passos

1. **Escolha os artigos.** Use os que a pessoa pediu ou os que o edital cobra. Faça até 8 artigos por PDF. Lei inteira vira vários PDFs, por capítulo.
2. **Baixe a lei vigente** do Planalto. O script tira o texto revogado, que aparece riscado na página:
   `python3 <pasta-da-skill>/scripts/lei_vigente.py <endereço> lei.txt`
   - Sem acesso à internet, peça que a pessoa salve a página do Planalto (Ctrl+S) e envie o arquivo `.html`. O mesmo comando aceita o arquivo.
   - Lei estadual, municipal ou regulamento: use o site oficial do órgão ou o texto que a pessoa enviar. Grave em `lei.txt` com um dispositivo por linha e cada artigo começando com `Art.`.
   - Se o edital fixar uma data de corte para a legislação, avise quando o artigo tiver mudado depois dela.
3. **Escreva `treino.txt`** no formato abaixo, copiando os trechos de `lei.txt`. Veja `references/exemplo.txt`.
4. **Gere o PDF:** `python3 <pasta-da-skill>/scripts/gera_lei.py treino.txt lei.txt "Lei seca LGPD.pdf"`
   Se um trecho não for igual ao oficial, o script para e mostra a linha. Corrija o trecho, nunca o `lei.txt`.
5. **Olhe as páginas** antes de entregar e releia cada item com o gabarito. Artigo longo rende melhor em dois blocos `@` (caput e parágrafos, por exemplo). Espaço em branco no fim da página é normal: não mude o estilo por isso.
6. **Entregue o PDF** com a data da consulta e o que não foi conferido.

## Formato do arquivo

```
LEI: LGPD (Lei nº 13.709/2018)
FONTE: endereço da página oficial
DATA: dia da consulta
@ Art. 6º | Tema do artigo
R: explicação curta, com **negrito** no que se decora
T: trecho oficial com {{palavra que vira lacuna}}
C: trecho oficial | por que está certo
E: trecho oficial | palavra da lei => palavra trocada | por que está errado
```

Use uma linha `T` por inciso, parágrafo ou alínea. No `E`, escreva o trecho **correto**: o script faz a troca e monta o gabarito. O campo `R` é o único que o script não confere.

## Conteúdo

- **Lacuna** é o que a banca troca: prazo, número, quórum, quem faz, "poderá" e "deverá", "salvo" e "exceto". Use 1 a 3 por linha. Não tire palavra que dá para adivinhar pela gramática.
- **Troca** deve ser plausível: um conceito vizinho, outro prazo que existe na mesma lei, "vedado" por "permitido". Troca absurda não treina.
- Faça 3 a 6 itens por artigo, misture certos e errados sem padrão e corte o trecho em um ponto que não mude o sentido.
- O item precisa fazer sentido sozinho. Se cortar uma exceção do artigo, ele deixa de ser verdadeiro: não corte.
- O comentário explica a diferença, não repete a lei. Só cite jurisprudência, prazo de regulamento ou outra lei se tiver conferido na fonte.
