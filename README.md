![Capa do Maphion: três elefantes em forma de letra m, que ganham camadas de cor em 1, 7 e 21 dias](docs/capa.png)

# Maphion

Skills para o Claude que ajudam quem estuda para concurso. Instale o pacote com todas ou só as que quiser.

| Skill | O que você pede | O que recebe |
|---|---|---|
| [`mapas-de-estudo`](#mapas-de-estudo) | "Faça um mapa de Kafka para o Bacen" | PDF com um mapa por página |
| [`lei-seca`](#lei-seca) | "Quero decorar o art. 6º da LGPD" | PDF com texto oficial, lacunas, certo ou errado e gabarito |
| [`cronograma-de-estudos`](#cronograma-de-estudos) | "Organiza meu estudo até a prova" | PDF semana a semana, com revisões em 1, 7 e 21 dias |
| [`flashcards-anki`](#flashcards-anki) | "Transforma meus mapas em flashcards" | Arquivo pronto para importar no Anki |
| [`corretor-de-discursiva`](#corretor-de-discursiva) | "Corrige minha discursiva" | Nota estimada, erros marcados e o que melhorar primeiro |

O Claude pode errar. Confira leis, prazos e números na fonte oficial antes de decorar.

## Como instalar

Escolha a opção que combina com o Claude que você usa.

### Claude no navegador ou no aplicativo

1. Baixe o pacote com todas as skills: [`maphion.zip`](https://github.com/euhurias/skill-maphion/raw/main/maphion.zip). Não descompacte.
2. No Claude, abra **Settings > Capabilities** e ligue **Code execution and file creation** (em algumas contas, **Create and edit files**).
3. Abra [claude.ai/plugins](https://claude.ai/plugins), clique em **Add**, depois em **Upload plugin**, e envie o ZIP.
4. Confira se as skills aparecem ligadas na [sua lista de skills](https://claude.ai/customize/skills/yours).

Se a sua conta ainda mostra **Customize** no menu, ela só aceita uma skill por vez. Vá em **Customize > Skills**, clique em **+**, em **Create skill** e em **Upload a skill**, e envie os ZIPs separados: [`mapas-de-estudo.zip`](https://github.com/euhurias/skill-maphion/raw/main/mapas-de-estudo.zip), [`lei-seca.zip`](https://github.com/euhurias/skill-maphion/raw/main/lei-seca.zip), [`cronograma-de-estudos.zip`](https://github.com/euhurias/skill-maphion/raw/main/cronograma-de-estudos.zip), [`flashcards-anki.zip`](https://github.com/euhurias/skill-maphion/raw/main/flashcards-anki.zip), [`corretor-de-discursiva.zip`](https://github.com/euhurias/skill-maphion/raw/main/corretor-de-discursiva.zip).

Os nomes dos menus podem mudar. A [ajuda oficial](https://support.claude.com/en/articles/12512180-use-skills-in-claude) traz os passos atuais.

### Claude Code

Dentro do Claude Code, rode um comando de cada vez:

```
/plugin marketplace add euhurias/skill-maphion
/plugin install maphion@mapas-de-estudo
```

O plugin `maphion` traz as cinco skills. Para instalar só uma, troque o segundo comando:

```
/plugin install lei-seca@mapas-de-estudo
```

Os nomes são `mapas-de-estudo`, `lei-seca`, `cronograma-de-estudos`, `flashcards-anki` e `corretor-de-discursiva`. Escolha o pacote ou as separadas, não os dois: a mesma skill apareceria repetida. Quem já tinha o `mapas-de-estudo` pode rodar `/plugin uninstall mapas-de-estudo@mapas-de-estudo` antes de instalar o pacote.

Se a skill não aparecer, reinicie o Claude Code.

### Claude Code, cópia manual

```bash
git clone https://github.com/euhurias/skill-maphion.git
mkdir -p ~/.claude/skills
cp -r skill-maphion/skills/* ~/.claude/skills/
```

## Requisitos

No Claude Code, as skills usam os programas do seu computador:

| Skill | Python 3 | Chrome ou Chromium | Poppler |
|---|---|---|---|
| `mapas-de-estudo` | sim | sim | sim |
| `lei-seca` | sim | sim | para conferir as páginas |
| `cronograma-de-estudos` | sim | sim | para conferir as páginas |
| `flashcards-anki` | sim | não | não |
| `corretor-de-discursiva` | sim | não | não |

Nenhuma precisa de biblioteca extra do Python. O Poppler se instala assim:

| Sistema | Comando |
|---|---|
| Ubuntu ou Debian | `sudo apt install poppler-utils` |
| macOS | `brew install poppler` |
| Windows | `scoop install poppler` |

Os scripts foram testados no Linux. No macOS e no Windows, eles procuram o Chrome na pasta padrão de instalação, mas isso ainda não foi testado.

## As skills

Peça em português comum. O Claude escolhe a skill pelo pedido.

### mapas-de-estudo

<img src="docs/mapa-exemplo.png" alt="Mapa de exemplo sobre ETL, ELT e CDC" width="480">

Cria um PDF com capa, índice e um assunto por página. Cada mapa traz conceito-chave, fluxo, ideia central, 4 quadros com regras e exceções, síntese, exemplo, pegadinha, passo mental, termos e controle de revisão. Veja o [PDF de exemplo](docs/exemplo.pdf).

- "Crie os mapas de Direito Administrativo deste edital", com o edital anexado.
- "Quero mapas mentais de LGPD para a ANPD, no estilo Cebraspe."

Para mudar cores e tamanhos, edite [`mapa.css`](skills/mapas-de-estudo/assets/mapa.css) e a lista `CORES` em [`gera_mapas.py`](skills/mapas-de-estudo/scripts/gera_mapas.py).

### lei-seca

<img src="docs/lei-seca-exemplo.png" alt="Página de treino do art. 6º da LGPD, com lacunas e itens de certo ou errado" width="480">

Usa o texto oficial do Planalto, sem os trechos revogados. Antes de gerar o PDF, o script compara cada trecho com a lei e para se houver diferença. Só a explicação em português claro e os comentários do gabarito são escritos pelo Claude. Veja o [PDF de exemplo](docs/exemplo-lei-seca.pdf).

- "Quero treinar os arts. 5º e 37 da Constituição."
- "Faz troca de palavras com o capítulo de sanções da LGPD."

Se o Claude não conseguir abrir o site do Planalto, salve a página da lei no navegador e envie o arquivo.

### cronograma-de-estudos

<img src="docs/cronograma-exemplo.png" alt="Uma semana do cronograma, com assuntos novos, revisões e questões em cada dia" width="640">

Distribui os tópicos pelas horas que você tem, de acordo com o peso de cada disciplina. Reserva as revisões e deixa a última semana sem assunto novo. Se não couber, diz quantas horas faltam. Veja o [PDF de exemplo](docs/exemplo-cronograma.pdf).

- "Tenho 2 horas por dia e a prova é em 14 de março. Monta meu cronograma com este edital."
- "Perdi uma semana, refaz meu cronograma." Guarde o arquivo `plano.txt` para isso.

### flashcards-anki

Aproveita o arquivo `mapas.txt` do Maphion ou cria os cartões a partir de um resumo. No Anki do computador, use **Arquivo > Importar**. O baralho, a frente e o verso já vêm preenchidos.

- "Transforma meus mapas em flashcards."
- "Faz cartões do Anki com este resumo."

### corretor-de-discursiva

Corrige pelos critérios do edital e estima a nota. Funciona melhor com o enunciado, a banca e o edital. Aceita foto da folha. A nota é uma estimativa: a banca pode dar outra.

- "Corrige minha discursiva, a banca é Cebraspe", com o texto e o enunciado.
- "O que mais tiraria ponto neste parecer?"

## Usar os scripts sem o Claude

O conteúdo fica em arquivos de texto simples. Cada skill tem um `references/exemplo.txt` para copiar e um `SKILL.md` que explica o formato. Na pasta do repositório:

```bash
python3 skills/mapas-de-estudo/scripts/gera_mapas.py skills/mapas-de-estudo/references/exemplo.txt "Meus mapas.pdf"
python3 skills/lei-seca/scripts/gera_lei.py skills/lei-seca/references/exemplo.txt skills/lei-seca/references/exemplo-lei.txt "Lei seca.pdf"
python3 skills/cronograma-de-estudos/scripts/cronograma.py skills/cronograma-de-estudos/references/exemplo.txt "Cronograma.pdf" 2027-01-04
python3 skills/flashcards-anki/scripts/gera_cartoes.py skills/mapas-de-estudo/references/exemplo.txt "Flashcards.txt"
```

## Problemas comuns

| Mensagem ou sintoma | O que fazer |
|---|---|
| `Preciso do Chrome ou do Chromium para gerar o PDF.` | Instale o Chrome ou o Chromium |
| `Texto grande demais. Encurte ou divida: ...` | Encurte o mapa indicado ou divida em dois |
| `este trecho não está igual no Art. ... oficial` | Copie o trecho de novo do arquivo da lei |
| `Não cabe até a prova: ...` | Aumente as horas, reduza o tempo dos tópicos ou corte os de menor peso |
| `Corrija o arquivo: ...` | Corrija os campos e as linhas que a mensagem lista |
| Erro que cita `pdftotext` | Instale o Poppler |
| O Claude não usa a skill | Confira se ela está ligada e escreva o nome dela, como "use a skill lei-seca" |

## O que há no repositório

```
.claude-plugin/     ícone e dados para instalar pelo Claude Code
docs/               imagens e PDFs de exemplo
*.zip               pacotes para enviar ao Claude
skills/             uma pasta por skill, com SKILL.md, scripts e exemplos
testes/             python3 -m unittest discover testes
```

## Licença

O projeto usa a [licença MIT](LICENSE): você pode usar, mudar, distribuir e vender, desde que mantenha o aviso de direitos autorais.

As fontes Boogaloo, Patrick Hand e Onest têm licença própria, a SIL Open Font License 1.1. Os textos estão na pasta `assets` de cada skill.
