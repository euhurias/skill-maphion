"""Uso: python3 gera_mapas.py mapas.txt "Saida.pdf" """
import base64, html, re, shutil, subprocess, sys, tempfile
from pathlib import Path

A = Path(__file__).resolve().parent.parent / 'assets'
CORES = ['#1f6fe0', '#d6243a', '#0f8f83', '#7440bf', '#c26a00', '#14213d']
QTD = {'F': (' > ', 3, 3), 'S': (' > ', 3, 3), 'M': (' ; ', 3, 5), 'L': (' ; ', 3, 5), 'X': (' ; ', 3, 3), 'P': (' || ', 2, 2)}


def rico(s):
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(s.strip(), quote=False))


def itens(s):
    return [x.strip() for x in s.split(' ; ')]


def le(txt):
    topo, blocos, erros, m = {}, [], [], None
    for n, l in enumerate(txt.splitlines(), 1):
        t = re.match(r'(CAPA|SUB|FAIXA|INTRO): (.+)', l)
        c = re.match(r'([CFIKSEPMLX]): (.+)', l)
        if t:
            topo[t[1]] = t[2]
        elif l.startswith('## '):
            blocos.append({'t': l[3:], 'mapas': []})
        elif l.startswith('@ ') and blocos and ' | ' in l:
            m = dict(zip('ts', l[2:].split(' | ', 1)), K=[], linha=n)
            blocos[-1]['mapas'].append(m)
        elif c and m:
            m['K'].append(c[2]) if c[1] == 'K' else m.__setitem__(c[1], c[2])
        elif l.strip():
            erros.append(f'linha {n}: não entendi "{l[:50]}"')
    erros += [f'falta {k}:' for k in ('CAPA', 'SUB', 'FAIXA', 'INTRO') if k not in topo]
    for m in (m for b in blocos for m in b['mapas']):
        onde = f'mapa "{m["t"]}" (linha {m["linha"]})'
        erros += [f'{onde}: falta {k}:' for k in 'CFISEPMLX' if k not in m]
        if len(m['K']) != 4 or any(' :: ' not in k for k in m['K']):
            erros.append(f'{onde}: são 4 linhas K no formato "Título :: item ; item"')
        for k, (sep, a, b) in QTD.items():
            if k in m and not a <= len(m[k].split(sep)) <= b:
                erros.append(f'{onde}: {k} deve ter {a if a == b else f"{a} a {b}"} partes separadas por "{sep.strip()}"')
        if any(' = ' not in x for x in itens(m.get('L', ''))) and 'L' in m:
            erros.append(f'{onde}: cada item de L precisa de "termo = definição"')
    if not any(b['mapas'] for b in blocos):
        erros.append('nenhum mapa encontrado')
    if erros:
        sys.exit('Corrija o arquivo:\n' + '\n'.join(erros))
    return topo, blocos


def card(k, cor):
    t, v = k.split(' :: ', 1)
    return f'<div class="card" style="--c:{cor}"><h3>{rico(t)}</h3>' + ''.join(f'<p>{rico(x)}</p>' for x in itens(v)) + '</div>'


def pagina(topo, bloco, m, i):
    fluxo = '<i>➜</i>'.join(f'<span class="bola b{j}">{rico(x)}</span>' for j, x in enumerate(m['F'].split(' > ')))
    sint = '<i>➜</i>'.join(f'<b style="color:{c}">{rico(x)}</b>' for x, c in zip(m['S'].split(' > '), ['#c81e33', '#0c7a70', '#1b5fc4']))
    err, certo = m['P'].split(' || ')
    lembre = ''.join('<tr><th>{}</th><td>{}</td></tr>'.format(*map(rico, x.split(' = ', 1))) for x in itens(m['L']))
    k = m['K']
    return f'''<section class="mapa"><header><div class="f1">{rico(topo['FAIXA'])}</div><div class="f2">{rico(bloco)}</div>
<h1>{rico(m['t'])}</h1><div class="f3">{rico(m['s'])}</div></header>
<div class="linha topo"><div class="conceito"><h3>CONCEITO-CHAVE</h3><p>{rico(m['C'])}</p></div>
<div class="fluxo">{fluxo}</div><div class="nota"><h3>IDEIA CENTRAL</h3><p>{rico(m['I'])}</p></div></div>
<div class="linha">{card(k[0], CORES[0])}{card(k[1], CORES[1])}{card(k[2], CORES[2])}</div>
<div class="sintese">SÍNTESE <i>➜</i> {sint}</div>
<div class="linha">{card(k[3], CORES[3])}<div class="card" style="--c:{CORES[2]}"><h3>Exemplo</h3><p>{rico(m['E'])}</p></div>
<div class="card peg" style="--c:{CORES[1]}"><h3>Cuidado com a pegadinha</h3><p>“{rico(err)}”</p><p><b class="e">ERRADO.</b> {rico(certo)}</p></div></div>
<div class="linha"><div class="card" style="--c:{CORES[3]}"><h3>Passo mental</h3><ol>{''.join(f'<li>{rico(x)}</li>' for x in itens(m['M']))}</ol></div>
<div class="card largo" style="--c:{CORES[0]}"><h3>Lembre rápido</h3><table>{lembre}</table></div></div>
<div class="fixar"><b>PARA FIXAR:</b>{''.join(f'<span>☐ {rico(x)}</span>' for x in itens(m['X']))}</div>
<footer><span>Mapa {i}</span><span>Revisei em: ☐ 1 dia ☐ 7 dias ☐ 21 dias</span></footer></section>'''


def confere(pdf, titulos):
    """O que passa do fim da folha some no PDF, então cada mapa precisa ter o rodapé dentro da página."""
    t = subprocess.run(['pdftotext', '-bbox', pdf, '-'], check=True, capture_output=True, text=True).stdout
    ok = [p for p in t.split('<page ')[1:] if any(float(y) <= 840 for y in re.findall(r'yMax="([\d.]+)">Revisei<', p))]
    if len(ok) != len(titulos):
        vistos = {int(x) for p in ok for x in re.findall(r'>Mapa</word>\s*<word[^>]*>(\d+)<', p)[-1:]}
        ruins = [t for i, t in enumerate(titulos, 1) if i not in vistos]
        sys.exit('Texto grande demais. Encurte ou divida: ' + '; '.join(ruins))


def main(entrada, saida):
    topo, blocos = le(Path(entrada).read_text(encoding='utf-8'))
    corpo = ind = ''
    titulos = []
    for n, b in enumerate(blocos):
        ind += f'<div class="bl" style="--c:{CORES[n % 6]}"><h3>{rico(b["t"])}</h3>'
        for m in b['mapas']:
            titulos.append(m['t'])
            corpo += pagina(topo, b['t'], m, len(titulos))
            ind += f'<p>{len(titulos)}. {rico(m["t"])}</p>'
        ind += '</div>'
    capa = f'''<section class="capa"><div class="f1">{rico(topo['CAPA'])}</div><h1>{rico(topo['SUB'])}</h1><p>{rico(topo['INTRO'])}</p>
<div class="cols">{ind}</div><p>Uso sugerido: leia o mapa, feche, responda ao passo mental de cabeça e só depois faça questões.</p></section>'''
    fontes = ''.join(f"@font-face{{font-family:'{n}';src:url(data:font/woff2;base64,{base64.b64encode((A / f).read_bytes()).decode()})}}"
                     for n, f in (('Boogaloo', 'boogaloo.woff2'), ('Patrick', 'patrick-hand.woff2')))
    css = fontes + (A / 'mapa.css').read_text(encoding='utf-8')
    nav = next(filter(None, map(shutil.which, ('google-chrome', 'chromium', 'chromium-browser', 'chrome',
               '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', r'C:\Program Files\Google\Chrome\Application\chrome.exe'))), None)
    if not nav:
        sys.exit('Preciso do Chrome ou do Chromium para gerar o PDF.')
    with tempfile.TemporaryDirectory() as d:
        h = Path(d, 'm.html')
        h.write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>{rico(topo["CAPA"])}</title><style>{css}</style><body>{capa}{corpo}</body></html>', encoding='utf-8')
        subprocess.run([nav, '--headless', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={Path(saida).resolve()}', h.as_uri()],
                       check=True, capture_output=True, timeout=300)
    confere(saida, titulos)
    print(f'{len(titulos)} mapas em {saida}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
