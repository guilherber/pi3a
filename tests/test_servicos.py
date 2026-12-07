import unittest

from servidor.config import CAMPOS_PUBLICOS
from servidor.repositorio import carregar_pontos
from servidor.servicos import ServicoConsulta, distancia_km


class TestServicos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servico = ServicoConsulta(carregar_pontos("dados/pontos.geojson", CAMPOS_PUBLICOS))

    def test_distancia_conhecida(self):
        # Goiânia -> Brasília: ~173 km em linha reta
        self.assertAlmostEqual(distancia_km(-16.6869, -49.2648, -15.7939, -47.8828), 173, delta=5)

    def test_proximos_ordenado_e_limitado(self):
        r = self.servico.proximos(-16.68, -49.26, 2)
        self.assertEqual(len(r), 2)
        self.assertEqual([p["distancia_km"] for p in r], sorted(p["distancia_km"] for p in r))

    def test_por_bairro_ignora_maiusculas_e_espacos(self):
        self.assertEqual(len(self.servico.por_bairro("  setor faiçalville ")), 1)

    def test_bairros(self):
        self.assertEqual(len(self.servico.bairros()), 5)
