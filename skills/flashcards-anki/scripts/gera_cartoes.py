"""Uso: python3 gera_cartoes.py mapas.txt cartoes.txt

Lê o arquivo do Maphion (linhas L, P e C) e linhas extras "Q: pergunta || resposta"."""
import html, re, sys
from pathlib import Path


def rico(s):
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(s.strip().replace('\t', ' '), quote=False))


def cartoes(txt):
    """Devolve [(baralho, frente, verso)]."""
    capa = re.search(r'^CAPA: (.+)', txt, re.M)
    raiz, bloco, mapa, r, erros = capa[1].strip() if capa else 'Maphion', '', '', [], []
    for n, l in enumerate(txt.splitlines(), 1):
        if l.startswith('## '):
            bloco, mapa = l[3:].strip(), ''
        elif l.startswith('@ '):
            mapa = l[2:].split(' | ')[0].strip()
        elif c := re.match(r'([LPCQ]): (.+)', l):
            pares, s = [], c[2]
            if c[1] == 'L':
                pares = [(f'O que é <b>{rico(t)}</b>?', rico(d)) for t, _, d in (x.partition(' = ') for x in s.split(' ; ')) if d]
            elif c[1] == 'C' and '**' in s:
                pares = [(re.sub(r'<b>.+?</b>', '<b>[...]</b>', rico(s)), rico(s))]
            elif c[1] in 'PQ' and s.count(' || ') == 1:
                a, b = map(rico, s.split(' || '))
                pares = [(f'Certo ou errado? {a}', f'<b>ERRADO.</b> {b}') if c[1] == 'P' else (a, b)]
            if not pares and c[1] != 'C':
                erros.append(f'linha {n}: não consegui montar cartão com "{l[:50]}"')
            # O nome do mapa na frente dá contexto e evita que o Anki junte termos iguais de mapas diferentes.
            r += [('::'.join(filter(None, (raiz.replace('::', ' '), bloco.replace('::', ' ')))), f'<small>{rico(mapa or bloco)}</small><br>{f}', v) for f, v in pares]
    vistos = set()
    erros += [f'frente repetida: "{f}"' for _, f, _ in r if f in vistos or vistos.add(f)]
    if not r:
        erros.append('nenhum cartão encontrado')
    if erros:
        sys.exit('Corrija o arquivo:\n' + '\n'.join(erros))
    return r


def main(entrada, saida):
    r = cartoes(Path(entrada).read_text(encoding='utf-8'))
    topo = '#separator:tab\n#html:true\n#notetype:Basic\n#deck column:3\n'
    campo = lambda s: '"' + s.replace('"', '""') + '"'
    Path(saida).write_text(topo + ''.join('\t'.join(map(campo, (f, v, b))) + '\n' for b, f, v in r), encoding='utf-8')
    print(f'{len(r)} cartões em {saida}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
