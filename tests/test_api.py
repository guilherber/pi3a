"""Testa as rotas e a validação da API, sem rede (TestClient)."""
import unittest

from fastapi.testclient import TestClient

from servidor.api import criar_app
from servidor.config import CAMPOS_PUBLICOS
from servidor.repositorio import carregar_pontos
from servidor.servicos import ServicoConsulta


class TestAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        servico = ServicoConsulta(carregar_pontos("dados/pontos.geojson", CAMPOS_PUBLICOS))
        cls.c = TestClient(criar_app(servico))

    def test_proximos(self):
        r = self.c.get("/ecopontos/proximos", params={"lat": -16.68, "lon": -49.26, "n": 2})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.json()), 2)

    def test_coordenada_fora_do_intervalo(self):
        r = self.c.get("/ecopontos/proximos", params={"lat": 200, "lon": 0})
        self.assertEqual(r.status_code, 422)

    def test_valor_nao_numerico(self):
        r = self.c.get("/ecopontos/proximos", params={"lat": "abc", "lon": 0})
        self.assertEqual(r.status_code, 422)

    def test_n_acima_do_limite(self):
        r = self.c.get("/ecopontos/proximos", params={"lat": 0, "lon": 0, "n": 9999})
        self.assertEqual(r.status_code, 422)

    def test_campos_internos_nao_vazam(self):
        r = self.c.get("/ecopontos/proximos", params={"lat": -16.68, "lon": -49.26, "n": 10})
        for p in r.json():
            self.assertNotIn("operador", p)
            self.assertNotIn("fonte", p)

    def test_por_bairro(self):
        r = self.c.get("/ecopontos", params={"bairro": "Jardim São José"})
        self.assertEqual(len(r.json()), 1)

    def test_bairro_vazio_recusado(self):
        self.assertEqual(self.c.get("/ecopontos", params={"bairro": ""}).status_code, 422)
