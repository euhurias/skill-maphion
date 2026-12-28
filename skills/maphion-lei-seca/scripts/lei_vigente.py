"""Uso: python3 lei_vigente.py <endereço ou .html do Planalto> lei.txt

Guarda só o texto em vigor: tira o que o Planalto mostra riscado e as notas de alteração."""
import re, sys, urllib.request
from html.parser import HTMLParser
from pathlib import Path

NOTA = re.compile(r'\((?:Redação dada|Inclu[ií]d|Vide|Vigência|Regulament|Produção de efeito|Renumerad|Acrescid|Promulga|'
                  r'Revogad[oa] pel|Expressão suprimida|Convertida)[^()]*(?:\([^()]*\)[^()]*)*\)')
VAZIAS = {'br', 'img', 'hr', 'meta', 'link', 'input', 'col', 'area', 'base'}
BLOCOS = {'p', 'div', 'br', 'tr', 'table', 'h1', 'h2', 'h3', 'h4', 'li', 'blockquote'}


class Vigente(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pilha, self.out = [], []

    def handle_starttag(self, tag, attrs):
        if tag in BLOCOS:
            self.out.append('\n')
        if tag not in VAZIAS:
            estilo = (dict(attrs).get('style') or '').replace(' ', '').lower()
            some = tag in ('strike', 's', 'del', 'style', 'script', 'title') or 'line-through' in estilo
            self.pilha.append((tag, some))

    def handle_endtag(self, tag):
        if tag in BLOCOS:
            self.out.append('\n')
        for i in range(len(self.pilha) - 1, -1, -1):
            if self.pilha[i][0] == tag:
                # O HTML do Planalto fecha etiquetas fora de ordem: tira só a que fechou.
                del self.pilha[i]
                break

    def handle_data(self, d):
        if not any(some for _, some in self.pilha):
            self.out.append(re.sub(r'\s+', ' ', d))


def limpa(html):
    p = Vigente()
    p.feed(html)
    linhas = (re.sub(r'(?<=[;.:] )Vigência$|(?<=ou )Vigência$', '', re.sub(r'\s+', ' ', NOTA.sub('', l)).strip()).strip() for l in ''.join(p.out).split('\n'))
    return '\n'.join(l for l in linhas if l) + '\n'


def main(origem, saida):
    if origem.startswith('http'):
        pedido = urllib.request.Request(origem, headers={'User-Agent': 'Mozilla/5.0'})
        bruto = urllib.request.urlopen(pedido, timeout=60).read()
    else:
        bruto = Path(origem).read_bytes()
    try:
        html = bruto.decode('utf-8')
    except UnicodeDecodeError:
        html = bruto.decode('cp1252', 'replace')
    texto = limpa(html)
    if not re.search(r'^Art\. ?1', texto, re.M):
        sys.exit('Não achei o Art. 1º. Confira se a página é a do texto da lei.')
    Path(saida).write_text(texto, encoding='utf-8')
    print(f'{len(re.findall(r"^Art[.] ?[0-9]", texto, re.M))} artigos em {saida}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
