![Capa do Memorix: três elefantes em forma de letra m, que ganham camadas de cor em 1, 7 e 21 dias](docs/capa.png)

# Memorix

Skill para o Claude que cria PDFs de mapas de estudo para concurso, com um assunto por página A4.

Você pede o assunto ou envia o edital. O Claude escreve o conteúdo, e um script monta o PDF com capa, índice e um mapa por página. Veja o [PDF de exemplo](docs/exemplo.pdf), com 5 mapas de engenharia de dados.

## O que vem em cada mapa

<img src="docs/mapa-exemplo.png" alt="Mapa de exemplo sobre ETL, ELT e CDC" width="480">

| Parte | Para que serve |
|---|---|
| Conceito-chave | A definição, com negrito no que se decora |
| Fluxo | O processo em 3 passos |
| Ideia central | A frase que fica na cabeça |
| 4 quadros | A regra, os tipos e as exceções |
| Síntese | O assunto em 3 palavras |
| Exemplo | Um caso concreto, de preferência com conta |
| Pegadinha | Uma afirmação errada, como a banca escreveria, e a correção |
| Passo mental | As perguntas que resolvem a questão, em ordem |
| Lembre rápido | Termos e definições curtas |
| Para fixar | 3 lembretes para marcar |
| Rodapé | Controle de revisão em 1, 7 e 21 dias |

## Como instalar

Escolha a opção que combina com o Claude que você usa. Na instalação e na lista de skills, o Memorix aparece com o nome técnico `mapas-de-estudo`.

### Claude no navegador ou no aplicativo

1. Baixe o arquivo [`mapas-de-estudo.zip`](https://github.com/euhurias/skill-publicada-no-github/raw/main/mapas-de-estudo.zip). Não descompacte.
2. No Claude, abra **Settings > Capabilities** e ligue **Code execution and file creation** (em algumas contas, **Create and edit files**).
3. Abra [claude.ai/plugins](https://claude.ai/plugins), clique em **Add** e depois em **Upload plugin**. Se a sua conta ainda mostra **Customize** no menu, vá em **Customize > Skills**, clique em **+**, em **Create skill** e em **Upload a skill**.
4. Envie o ZIP e confira se a skill aparece ligada na [sua lista de skills](https://claude.ai/customize/skills/yours).

Os nomes dos menus podem mudar. A [ajuda oficial](https://support.claude.com/en/articles/12512180-use-skills-in-claude) traz os passos atuais.

### Claude Code

Dentro do Claude Code, rode um comando de cada vez:

```
/plugin marketplace add euhurias/skill-publicada-no-github
/plugin install mapas-de-estudo@mapas-de-estudo
```

Se a skill não aparecer, reinicie o Claude Code.

### Claude Code, cópia manual

```bash
git clone https://github.com/euhurias/skill-publicada-no-github.git
mkdir -p ~/.claude/skills
cp -r skill-publicada-no-github/skills/mapas-de-estudo ~/.claude/skills/
```

## Requisitos

No Claude Code, a skill usa os programas do seu computador:

- Python 3, sem nenhuma biblioteca extra
- Google Chrome ou Chromium, que transforma a página em PDF
- Poppler, que traz o `pdftotext` e o `pdftoppm`, usados para conferir as páginas

| Sistema | Como instalar o Poppler |
|---|---|
| Ubuntu ou Debian | `sudo apt install poppler-utils` |
| macOS | `brew install poppler` |
| Windows | `scoop install poppler` |

O script foi testado no Linux. No macOS e no Windows, ele procura o Chrome na pasta padrão de instalação, mas isso ainda não foi testado.

## Como usar

Peça em português comum. A skill é ativada quando o pedido fala em mapa, mapa mental ou resumo visual:

- "Faça um mapa de estudo de Kafka para o Bacen."
- "Crie os mapas de Direito Administrativo deste edital", com o edital anexado.
- "Quero mapas mentais de LGPD para a ANPD, no estilo Cebraspe."

O Claude pode errar. Confira leis, prazos e números na fonte oficial antes de decorar.

## Usar o script sem o Claude

O conteúdo fica em um arquivo de texto simples. Na pasta do repositório:

```bash
python3 skills/mapas-de-estudo/scripts/gera_mapas.py skills/mapas-de-estudo/references/exemplo.txt "Meus mapas.pdf"
```

Para criar os seus, copie o [`exemplo.txt`](skills/mapas-de-estudo/references/exemplo.txt) e troque o conteúdo. O [`SKILL.md`](skills/mapas-de-estudo/SKILL.md) explica cada campo e o tamanho certo dos textos.

Para mudar cores e tamanhos, edite [`mapa.css`](skills/mapas-de-estudo/assets/mapa.css) e a lista `CORES` em [`gera_mapas.py`](skills/mapas-de-estudo/scripts/gera_mapas.py).

## Problemas comuns

| Mensagem ou sintoma | O que fazer |
|---|---|
| `Preciso do Chrome ou do Chromium para gerar o PDF.` | Instale o Chrome ou o Chromium |
| `Texto grande demais. Encurte ou divida: ...` | Encurte o mapa indicado ou divida em dois |
| `Corrija o arquivo: ...` | Corrija os campos e as linhas que a mensagem lista |
| Erro que cita `pdftotext` | Instale o Poppler |
| O Claude não usa a skill | Confira se ela está ligada e escreva "use a skill mapas-de-estudo" |

## O que há no repositório

```
.claude-plugin/              ícone e dados para instalar pelo Claude Code
docs/                        imagens e PDF de exemplo
mapas-de-estudo.zip          pacote para enviar ao Claude
skills/mapas-de-estudo/
  SKILL.md                   instruções que o Claude segue
  scripts/gera_mapas.py      gera e confere o PDF
  assets/                    estilo e fontes
  references/exemplo.txt     5 mapas prontos
```

## Licença

O projeto usa a [licença MIT](LICENSE): você pode usar, mudar, distribuir e vender, desde que mantenha o aviso de direitos autorais.

As fontes Boogaloo e Patrick Hand têm licença própria, a SIL Open Font License 1.1. Os textos estão em [`assets`](skills/mapas-de-estudo/assets).
