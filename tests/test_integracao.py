import unittest
from decimal import Decimal
from integracao import combinar_relatorio


class TestIntegracao(unittest.TestCase):
    def test_media_e_total(self):
        jogos = [{'id': 1, 'titulo': 'Jogo A', 'preco': Decimal('100.00')}]
        medias = [{'_id': 1, 'media': 4.333333, 'total': 3}]
        resultado = combinar_relatorio(jogos, medias)
        self.assertEqual(resultado[0]['media'], 4.33)
        self.assertEqual(resultado[0]['total_avaliacoes'], 3)
        self.assertEqual(resultado[0]['titulo'], 'Jogo A')
        self.assertEqual(resultado[0]['preco'], Decimal('100.00'))

    def test_sem_avaliacoes(self):
        self.assertEqual(combinar_relatorio([{'id': 2}], [])[0],
                         {'id': 2, 'media': None, 'total_avaliacoes': 0})

    def test_relacao_por_id(self):
        jogos = [{'id': 1}, {'id': 2}]
        medias = [{'_id': 2, 'media': 5, 'total': 1}, {'_id': 99, 'media': 1, 'total': 1}]
        resultado = combinar_relatorio(jogos, medias)
        self.assertIsNone(resultado[0]['media'])
        self.assertEqual(resultado[1]['media'], 5)
        self.assertEqual(len(resultado), 2)

    def test_sem_jogos(self):
        self.assertEqual(combinar_relatorio([], []), [])


if __name__ == '__main__':
    unittest.main()
