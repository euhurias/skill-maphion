"""Uso: python3 gera_lei.py treino.txt lei.txt "Saida.pdf" """
import base64, html, re, shutil, subprocess, sys, tempfile
from pathlib import Path

A = Path(__file__).resolve().parent.parent / 'assets'
ARTIGO = re.compile(r'Art\. ?(\d{1,3}(?:\.\d{3})*)(?:[º°o](?!\w))?(-[A-Z]{1,2}\b)?')
LACUNA = re.compile(r'\{\{(.+?)\}\}')


def limpo(s):
    return re.sub(r'\s+', ' ', s).strip()


def esc(s):
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(s, quote=False))


def numero(s):
    m = ARTIGO.match(s)
    return m and m[1].replace('.', '') + (m[2] or '')


def artigos(lei):
    """Texto de cada artigo. Número repetido (Constituição e ADCT) fica junto."""
    r, atual = {}, None
    for l in lei.splitlines():
        atual = numero(l) or atual
        if atual:
            r[atual] = r.get(atual, '') + ' ' + limpo(l)
    return r


def le(txt, lei):
    topo, arts, erros, a = {}, [], [], None
    oficial = artigos(lei)
    for n, l in enumerate(txt.splitlines(), 1):
        t = re.match(r'(LEI|FONTE|DATA): (.+)', l)
        c = re.match(r'([RTEC]): (.+)', l)
        if t:
            topo[t[1]] = t[2].strip()
        elif l.startswith('@ ') and ' | ' in l:
            nome, tema = l[2:].split(' | ', 1)
            a = {'nome': nome.strip(), 'tema': tema.strip(), 'R': '', 'T': [], 'itens': [], 'linha': n}
            a['oficial'] = oficial.get(numero(a['nome']) or '', '')
            if not a['oficial']:
                erros.append(f'linha {n}: não achei "{nome}" no arquivo da lei')
            arts.append(a)
        elif c and a:
            campo, partes = c[1], c[2].split(' | ')
            if campo == 'R':
                a['R'] = c[2]
                continue
            trecho = limpo(LACUNA.sub(r'\1', partes[0]))
            if a['oficial'] and trecho not in a['oficial']:
                erros.append(f'linha {n}: este trecho não está igual no {a["nome"]} oficial: "{trecho[:70]}"')
            if campo == 'T':
                a['T'].append(limpo(c[2]))
            elif campo == 'C' and len(partes) == 2:
                a['itens'].append((trecho, True, partes[1]))
            elif campo == 'E' and len(partes) == 3 and ' => ' in partes[1]:
                de, para = map(str.strip, partes[1].split(' => ', 1))
                if trecho.count(de) != 1 or de == para:
                    erros.append(f'linha {n}: "{de}" precisa aparecer uma vez no trecho e mudar de verdade')
                a['itens'].append((trecho.replace(de, para), False, f'A lei diz “{de}”, não “{para}”. {partes[2]}'))
            else:
                erros.append(f'linha {n}: use "C: trecho | comentário" ou "E: trecho | de => para | comentário"')
        elif l.strip():
            erros.append(f'linha {n}: não entendi "{l[:50]}"')
    erros += [f'falta {k}:' for k in ('LEI', 'FONTE', 'DATA') if k not in topo]
    for a in arts:
        if not a['R'] or not a['itens'] or not any(LACUNA.search(t) for t in a['T']):
            erros.append(f'{a["nome"]} (linha {a["linha"]}): precisa de R:, de T: com {{{{lacuna}}}} e de itens C: ou E:')
    if not arts:
        erros.append('nenhum artigo encontrado')
    if erros:
        sys.exit('Corrija o arquivo:\n' + '\n'.join(erros))
    return topo, arts


def monta(topo, arts):
    corpo = gab = ''
    nl = ni = 0
    for a in arts:
        texto = ''.join(f'<p>{LACUNA.sub(r"<b>\1</b>", esc(t))}</p>' for t in a['T'])
        respostas, furos, itens, coment = [], '', '', ''
        for t in filter(LACUNA.search, a['T']):
            def furo(m):
                nonlocal nl
                nl += 1
                respostas.append(f'<b>{nl}.</b> {m[1]}')
                return f'<span class="furo"><sup>{nl}</sup></span>'
            furos += f'<p>{LACUNA.sub(furo, esc(t))}</p>'
        for frase, certo, por_que in a['itens']:
            ni += 1
            itens += f'<li value="{ni}">{esc(frase[0].upper() + frase[1:].rstrip(";:,. "))}. <em>☐ C&ensp;☐ E</em></li>'
            coment += f'<p><b>{ni}. {"CERTO" if certo else "ERRADO"}.</b> {esc(por_que)}</p>'
        cab = f'<header><h2>{esc(a["nome"])}</h2><span>{esc(a["tema"])}</span></header>'
        corpo += f'''<section>{cab}<h3>Texto da lei</h3><div class="lei">{texto}</div>
<h3>Em português claro</h3><p class="claro">{esc(a["R"])}</p></section>
<section>{cab}<h3>Complete sem olhar</h3><div class="furos">{furos}</div>
<h3>Certo ou errado</h3><ol>{itens}</ol><footer>Revisei em: ☐ 1 dia ☐ 7 dias ☐ 21 dias</footer></section>'''
        gab += f'<div class="gab"><h3>{esc(a["nome"])}: {esc(a["tema"])}</h3><p>Lacunas: {" &ensp; ".join(respostas)}</p>{coment}</div>'
    fontes = ''.join(f"@font-face{{font-family:Onest;font-weight:{p};src:url(data:font/woff2;base64,{base64.b64encode((A / f'onest-{p}.woff2').read_bytes()).decode()})}}" for p in (400, 800))
    return f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Lei seca: {esc(topo["LEI"])}</title>
<style>{fontes}{(A / 'lei.css').read_text(encoding='utf-8')}</style><body>
<div class="capa"><h1>{esc(topo["LEI"])}</h1><p>Texto conferido em {esc(topo["DATA"])}. Fonte: {esc(topo["FONTE"])}</p></div>
{corpo}<section><header><h2>Gabarito</h2></header>{gab}</section></body></html>''', nl, ni


def pdf(pagina, saida):
    nav = next(filter(None, map(shutil.which, ('google-chrome', 'chromium', 'chromium-browser', 'chrome',
               '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', r'C:\Program Files\Google\Chrome\Application\chrome.exe'))), None)
    if not nav:
        sys.exit('Preciso do Chrome ou do Chromium para gerar o PDF.')
    with tempfile.TemporaryDirectory() as d:
        h = Path(d, 'p.html')
        h.write_text(pagina, encoding='utf-8')
        subprocess.run([nav, '--headless', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={Path(saida).resolve()}', h.as_uri()],
                       check=True, capture_output=True, timeout=300)


def main(treino, lei, saida):
    topo, arts = le(Path(treino).read_text(encoding='utf-8'), Path(lei).read_text(encoding='utf-8'))
    pagina, nl, ni = monta(topo, arts)
    pdf(pagina, saida)
    print(f'{len(arts)} artigos, {nl} lacunas e {ni} itens em {saida}')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
