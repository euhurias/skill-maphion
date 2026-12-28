"""Uso: python3 cronograma.py plano.txt "Saida.pdf" AAAA-MM-DD

A data é o primeiro dia do cronograma: hoje, ou o dia em que a pessoa retoma."""
import base64, html, math, re, shutil, subprocess, sys, tempfile
from datetime import date, timedelta
from pathlib import Path

A = Path(__file__).resolve().parent.parent / 'assets'
SEM = ['seg', 'ter', 'qua', 'qui', 'sex', 'sab', 'dom']
MES = 'jan fev mar abr mai jun jul ago set out nov dez'.split()
REVISOES = [1, 7, 21]
MIN_REV, BLOCO, BLOCO_MIN = 15, 60, 30
MAX_QUESTOES = 120
RETA_FINAL = 7  # últimos dias sem assunto novo
CORES = ['#e5dbff', '#ffd9e6', '#ffe3cc', '#fff0bf', '#d3f3ea', '#d8e9ff', '#eadfd6', '#e3efc9']


def le(txt):
    plano, erros = {'disc': [], 'folga': set()}, []

    def dia(s, n):
        try:
            return date.fromisoformat(s)
        except ValueError:
            erros.append(f'linha {n}: data inválida "{s}", use AAAA-MM-DD')

    for n, l in enumerate(txt.splitlines(), 1):
        l = l.strip()
        topico = re.fullmatch(r'(?:-|x ((?:[\d-]{10} )+)) ?(.+?) \| (\d+(?:\.\d+)?)', l)
        if m := re.fullmatch(r'PROVA: (\S+)', l):
            plano['prova'] = dia(m[1], n)
        elif m := re.fullmatch(r'HORAS: (.+)', l):
            pares = re.findall(r'(\w+) (\d+(?:\.\d+)?)', m[1].lower().replace('á', 'a'))
            if [d for d, _ in pares] != SEM or any(float(h) > 16 for _, h in pares):
                erros.append(f'linha {n}: escreva os sete dias, como "HORAS: seg 2 ter 2 qua 2 qui 2 sex 1.5 sab 4 dom 0"')
            plano['horas'] = [int(float(h) * 60) for _, h in pares]
        elif m := re.fullmatch(r'FOLGA: (.+)', l):
            plano['folga'] |= {dia(s, n) for s in m[1].split()}
        elif m := re.fullmatch(r'## (.+) \| (\d+(?:\.\d+)?)', l):
            plano['disc'].append({'nome': m[1], 'peso': float(m[2]), 'topicos': []})
            if not float(m[2]):
                erros.append(f'linha {n}: o peso precisa ser maior que zero')
        elif topico and plano['disc']:
            feito = [dia(s, n) for s in (topico[1] or '').split()]
            plano['disc'][-1]['topicos'].append({'nome': topico[2], 'min': round(float(topico[3]) * 60), 'feito': feito})
        elif l:
            erros.append(f'linha {n}: não entendi "{l[:60]}"')
    erros += [f'falta {k.upper()}:' for k in ('prova', 'horas') if not plano.get(k)]
    if not any(d['topicos'] for d in plano['disc']):
        erros.append('nenhum tópico encontrado')
    if erros:
        sys.exit('Corrija o arquivo:\n' + '\n'.join(erros))
    return plano


def monta(plano, inicio):
    """Devolve {dia: [(tipo, disciplina, texto, minutos)]}, o que não coube e as revisões que sobraram."""
    fila, revs, usado = [], [], []
    for i, d in enumerate(plano['disc']):
        fila.append([[t['nome'], t['min']] for t in d['topicos'] if not t['feito']])
        usado.append(sum(t['min'] for t in d['topicos'] if t['feito']))
        for t in d['topicos']:
            if t['feito']:  # a primeira data é o estudo; as outras são revisões feitas
                estudo, ultima = min(t['feito']), max(t['feito'])
                k = sum(estudo + timedelta(r) <= ultima for r in REVISOES)
                if k < len(REVISOES):
                    revs.append((estudo + timedelta(REVISOES[k]), k, i, t['nome'], estudo))
    vista, questoes = [bool(u) for u in usado], [0] * len(usado)
    agenda, dia = {}, inicio
    while dia < plano['prova']:
        hoje = agenda[dia] = []
        livre = 0 if dia in plano['folga'] else plano['horas'][dia.weekday()]
        for r in sorted(r for r in revs if r[0] <= dia):
            if livre < MIN_REV:
                break
            _, k, i, nome, estudo = r
            revs.remove(r)
            while k + 1 < len(REVISOES) and estudo + timedelta(REVISOES[k + 1]) <= dia:
                k += 1  # duas revisões atrasadas do mesmo assunto viram uma
            hoje.append(('rev', i, f'{nome} ({REVISOES[k]}d)', MIN_REV))
            livre -= MIN_REV
            if k + 1 < len(REVISOES):
                revs.append((estudo + timedelta(REVISOES[k + 1]), k + 1, i, nome, estudo))
        while dia < plano['prova'] - timedelta(RETA_FINAL) and any(fila):
            i = min((i for i, f in enumerate(fila) if f), key=lambda i: usado[i] / plano['disc'][i]['peso'])
            nome, falta = t = fila[i][0]
            bloco = falta if falta < BLOCO + BLOCO_MIN else BLOCO
            if bloco > livre:
                bloco = livre if livre >= BLOCO_MIN and falta - livre >= BLOCO_MIN else 0
            if not bloco:
                break
            hoje.append(('novo', i, nome, bloco))
            livre -= bloco
            usado[i] += bloco
            vista[i] = True
            t[1] -= bloco
            if not t[1]:
                fila[i].pop(0)
                revs.append((dia + timedelta(REVISOES[0]), 0, i, nome, dia))
        while livre >= MIN_REV and any(vista):
            i = min((i for i, v in enumerate(vista) if v), key=lambda i: questoes[i] / plano['disc'][i]['peso'])
            bloco = livre if livre <= MAX_QUESTOES else livre // 30 * 15
            hoje.append(('livre', i, 'Questões', bloco))
            questoes[i] += bloco
            livre -= bloco
        dia += timedelta(1)
    sobra = [(i, nome, m) for i, f in enumerate(fila) for nome, m in f]
    return agenda, sobra, sum(r[0] < plano['prova'] for r in revs)


def hm(m):
    return f'{m // 60}h{m % 60:02d}' if m >= 60 and m % 60 else f'{m // 60}h' if m >= 60 else f'{m}min'


def pagina(plano, agenda, inicio):
    e = lambda s: html.escape(s, quote=False)
    seg, semanas, n = inicio - timedelta(inicio.weekday()), '', 0
    while seg <= plano['prova']:
        n += 1
        cols = ''
        for j in range(7):
            d = seg + timedelta(j)
            blocos = ''.join(
                f'<div class="{tipo}"' + (f' style="background:{CORES[i % len(CORES)]}"' if tipo == 'novo' else '') + f'><b>☐ {hm(m)}</b> {e(txt)}'
                + f'<small>{"Revisão ▪ " if tipo == "rev" else ""}{e(plano["disc"][i]["nome"])}</small></div>'
                for tipo, i, txt, m in agenda.get(d, []))
            if d == plano['prova']:
                blocos = '<div class="prova">PROVA</div>'
            elif d in agenda and not blocos:
                blocos = '<p>Descanso</p>'
            cols += f'<td><h3>{SEM[j].replace("sab", "sáb")} {d.day}/{d.month}</h3>{blocos}</td>'
        fim = seg + timedelta(6)
        faltam = (plano['prova'] - max(seg, inicio)).days
        semanas += (f'<section><header><h1>Semana {n}</h1><span>{seg.day} {MES[seg.month - 1]} a {fim.day} {MES[fim.month - 1]}</span>'
                    f'<strong>{"faltam" if faltam != 1 else "falta"} {faltam} {"dias" if faltam != 1 else "dia"}</strong></header><table><tr>{cols}</tr></table></section>')
        seg += timedelta(7)
    fontes = ''.join(f"@font-face{{font-family:Onest;font-weight:{p};src:url(data:font/woff2;base64,{base64.b64encode((A / f'onest-{p}.woff2').read_bytes()).decode()})}}" for p in (400, 800))
    return f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Cronograma de estudos</title><style>{fontes}{(A / "cronograma.css").read_text(encoding="utf-8")}</style><body>{semanas}</body></html>'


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


def main(entrada, saida, inicio):
    plano, inicio = le(Path(entrada).read_text(encoding='utf-8')), date.fromisoformat(inicio)
    if inicio >= plano['prova']:
        sys.exit('A data de início precisa ser antes da prova.')
    agenda, sobra, atrasadas = monta(plano, inicio)
    if sobra:
        total = sum(m for *_, m in sobra)
        sem = max(1, math.ceil((plano['prova'] - inicio).days / 7) - 1)
        sys.exit(f'Não cabe até a prova: faltam {hm(total)}, cerca de {hm(math.ceil(total / sem))} a mais por semana.\nFicaram de fora:\n'
                 + '\n'.join(f'- {plano["disc"][i]["nome"]}: {nome} ({hm(m)})' for i, nome, m in sobra))
    pdf(pagina(plano, agenda, inicio), saida)
    soma = lambda tipo: hm(sum(m for bl in agenda.values() for t, _, _, m in bl if t == tipo))
    print(f'{saida}: {soma("novo")} de assunto novo, {soma("rev")} de revisão e {soma("livre")} de questões.')
    novos = [d for d, bl in agenda.items() if any(t == 'novo' for t, *_ in bl)]
    if novos:
        print(f'O assunto novo termina em {novos[-1]:%d/%m/%Y}.')
    for i, d in enumerate(plano['disc']):
        print(f'- {d["nome"]}: {hm(sum(m for bl in agenda.values() for t, j, _, m in bl if t == "novo" and j == i))}')
    if atrasadas:
        print(f'Atenção: {atrasadas} revisões não couberam antes da prova.')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
