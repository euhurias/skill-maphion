---
name: maphion-flashcards
description: Transforma mapas do Maphion, resumos, anotações ou PDF de estudo em flashcards prontos para importar no Anki, com baralho por disciplina. Use quando o pedido falar em flashcard, cartão, Anki, baralho ou "transforma meus mapas em perguntas", mesmo que a palavra skill não apareça. Não use para simulado ou lista de questões em PDF.
---

# Flashcards para o Anki

## Passos

1. **Ache o material.**
   - Se a pessoa tem o `mapas.txt` do Maphion, use direto. O script já aproveita o conceito-chave (`C`), a pegadinha (`P`) e o "Lembre rápido" (`L`), cerca de 6 cartões por mapa.
   - Se tem só o PDF, um resumo ou anotações, escreva um `cartoes-fonte.txt` com linhas `Q`, no formato abaixo.
2. **Complete com `Q`** as regras e exceções importantes que ficaram fora de `C`, `P` e `L`. Trabalhe em uma cópia do `mapas.txt`, porque o Maphion não aceita linhas `Q`.
3. **Gere o arquivo:** `python3 <pasta-da-skill>/scripts/gera_cartoes.py cartoes-fonte.txt "Flashcards ANPD.txt"`
4. **Releia os cartões** e confira lei, prazo e número na fonte oficial.
5. **Entregue o arquivo** com as instruções de importação abaixo.

## Formato

```
CAPA: nome do baralho principal
## Disciplina
@ Assunto
C: frase com **o que vira lacuna**
P: afirmação errada || correção
L: termo = definição ; termo = definição
Q: pergunta || resposta
```

O arquivo `references/exemplo.txt` mostra todos os tipos.

## Como escrever um bom cartão

- Uma pergunta, uma resposta. Lista com 5 itens vira 5 cartões ou uma frase com lacuna.
- Resposta curta: até 15 palavras.
- A pergunta precisa ter uma só resposta certa. "Fale sobre a ANPD" não serve.
- Prefira o que a banca troca: prazo, competência, exceção, conceito vizinho.
- Até 10 cartões por assunto. Baralho enorme é abandonado.

## Como importar

1. No Anki do computador, abra **Arquivo > Importar** e escolha o arquivo `.txt`.
2. Em tipo de nota, escolha **Básico** (**Basic**, em inglês). O baralho, a frente e o verso já vêm preenchidos.
3. Clique em **Importar** e sincronize para estudar no celular.

Ao importar de novo o mesmo arquivo corrigido, o Anki atualiza os cartões que têm a mesma frente e não perde o histórico de revisões.
