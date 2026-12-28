"""Rode na raiz do repositório: python3 -m unittest discover testes"""
import importlib.util, unittest
from datetime import date, timedelta
from pathlib import Path

S = Path(__file__).resolve().parent.parent / 'skills'


def carrega(caminho):
    spec = importlib.util.spec_from_file_location(Path(caminho).stem, S / caminho)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


vig = carrega('maphion-lei-seca/scripts/lei_vigente.py')
lei = carrega('maphion-lei-seca/scripts/gera_lei.py')
cron = carrega('maphion-cronograma/scripts/cronograma.py')
anki = carrega('maphion-flashcards/scripts/gera_cartoes.py')
le = lambda c: (S / c).read_text(encoding='utf-8')


class LeiSeca(unittest.TestCase):
    treino, oficial = le('maphion-lei-seca/references/exemplo.txt'), le('maphion-lei-seca/references/exemplo-lei.txt')

    def test_tira_texto_revogado_e_notas(self):
        t = vig.limpa('<p>Art. 1º Novo.<a>(Redação dada pela Lei nº 1 (um), de 2020)</a></p><p><strike><span>Art. 2º Velho.</strike></span></p>'
                      '<p><span style="text-decoration: line-through">I - velho;</span></p><p>I - (VETADO);</p>')
        self.assertEqual(t, 'Art. 1º Novo.\nI - (VETADO);\n')

    def test_numero_do_artigo(self):
        for s, n in (('Art. 6º As', '6'), ('Art. 5o Todos', '5'), ('Art. 55-A. Fica', '55-A'), ('Art. 1.015. Cabe', '1015'), ('Art. 10. O', '10'), ('Art. 1º-B Se', '1-B')):
            self.assertEqual(lei.numero(s), n)

    def test_troca_gera_item_errado(self):
        _, arts = lei.le(self.treino, self.oficial)
        frase, certo, _ = arts[0]['itens'][0]
        self.assertFalse(certo)
        self.assertTrue(frase.startswith('adequação: limitação'))

    def test_recusa_trecho_diferente_do_oficial(self):
        for ruim in (self.treino.replace('mínimo necessário}}', 'mínimo possível}}'), self.treino.replace('@ Art. 52 ', '@ Art. 6º ')):
            with self.assertRaises(SystemExit):
                lei.le(ruim, self.oficial)


class Cronograma(unittest.TestCase):
    texto, inicio = le('maphion-cronograma/references/exemplo.txt'), date(2027, 1, 4)

    def test_respeita_horas_folgas_e_revisoes(self):
        p = cron.le(self.texto)
        ag, sobra, atrasadas = cron.monta(p, self.inicio)
        self.assertEqual((sobra, atrasadas), ([], 0))
        for d, bl in ag.items():
            self.assertLessEqual(sum(b[3] for b in bl), 0 if d in p['folga'] else p['horas'][d.weekday()])
            if d >= p['prova'] - timedelta(7):
                self.assertFalse([b for b in bl if b[0] == 'novo'])
        for i, disc in enumerate(p['disc']):
            for t in disc['topicos']:
                novo = [d for d, bl in ag.items() for b in bl if b[:3] == ('novo', i, t['nome'])]
                self.assertEqual(sum(b[3] for bl in ag.values() for b in bl if b[:3] == ('novo', i, t['nome'])), t['min'])
                rev = [d for d, bl in ag.items() for b in bl if b[0] == 'rev' and b[1] == i and b[2].startswith(t['nome'] + ' (')]
                self.assertEqual(len(rev), 3)
                for dia, n in zip(rev, (1, 7, 21)):
                    self.assertGreaterEqual(dia, max(novo) + timedelta(n))

    def test_refaz_depois_de_perder_dias(self):
        t = self.texto.replace('- Interpretação de texto | 4', 'x 2027-01-05 2027-01-06 Interpretação de texto | 4')
        ag, sobra, _ = cron.monta(cron.le(t), date(2027, 1, 18))
        textos = [(d, b[2].split()[-1]) for d, bl in ag.items() for b in bl if 'Interpretação' in b[2]]
        self.assertEqual(textos, [(date(2027, 1, 18), '(7d)'), (date(2027, 1, 26), '(21d)')])
        self.assertFalse(sobra)

    def test_junta_revisoes_atrasadas_do_mesmo_assunto(self):
        for feito in ('2027-01-07', '2027-01-07 2027-01-18'):
            t = self.texto.replace('- Modelo relacional', f'x {feito} Modelo relacional')
            ag, *_ = cron.monta(cron.le(t), date(2027, 1, 18 if len(feito) == 10 else 19))
            dias = [(d.day, b[2].split()[-1]) for d, bl in ag.items() for b in bl if b[2].startswith('Modelo')]
            self.assertEqual(dias, [(18, '(7d)'), (28, '(21d)')] if len(feito) == 10 else [(28, '(21d)')])

    def test_avisa_quando_nao_cabe(self):
        self.assertTrue(cron.monta(cron.le(self.texto), date(2027, 2, 20))[1])


class Flashcards(unittest.TestCase):
    def test_usa_o_arquivo_do_maphion(self):
        r = anki.cartoes(le('maphion-mapas/references/exemplo.txt'))
        self.assertEqual(len(r), 30)
        self.assertEqual(len({f for _, f, _ in r}), 30)

    def test_recusa_frente_repetida(self):
        with self.assertRaises(SystemExit):
            anki.cartoes('## A\n@ B\nQ: x? || 1\nQ: x? || 2\n')


if __name__ == '__main__':
    unittest.main()
