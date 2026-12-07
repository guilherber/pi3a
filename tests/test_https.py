"""Sobe o servidor real com HTTPS e testa a segurança da comunicação."""
import socket
import threading
import time
import unittest

import requests
import uvicorn

from cliente.api_cliente import ClienteAPI
from servidor.api import criar_app
from servidor.certificado import garantir_certificado
from servidor.config import CAMPOS_PUBLICOS, CERTIFICADO, CHAVE
from servidor.repositorio import carregar_pontos
from servidor.servicos import ServicoConsulta

PORTA = 18443
URL = f"https://localhost:{PORTA}"


class TestHTTPS(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        garantir_certificado(CERTIFICADO, CHAVE)
        app = criar_app(ServicoConsulta(carregar_pontos("dados/pontos.geojson", CAMPOS_PUBLICOS)))
        cls.servidor = uvicorn.Server(uvicorn.Config(
            app, host="127.0.0.1", port=PORTA, log_level="warning",
            ssl_certfile=CERTIFICADO, ssl_keyfile=CHAVE))
        threading.Thread(target=cls.servidor.run, daemon=True).start()
        while not cls.servidor.started:
            time.sleep(0.05)

    @classmethod
    def tearDownClass(cls):
        cls.servidor.should_exit = True

    def test_consulta_via_https(self):
        self.assertEqual(len(ClienteAPI(URL, CERTIFICADO).bairros()), 5)

    def test_http_sem_tls_nao_recebe_dados(self):
        # Requisição HTTP em texto puro na porta HTTPS: nunca recebe os dados.
        with socket.create_connection(("127.0.0.1", PORTA), timeout=3) as s:
            s.sendall(b"GET /bairros HTTP/1.1\r\nHost: localhost\r\n\r\n")
            try:
                resposta = s.recv(4096)
            except (ConnectionResetError, socket.timeout):
                resposta = b""
        self.assertNotIn(b"Campinas", resposta)
        self.assertNotIn("Faiçalville".encode(), resposta)

    def test_certificado_nao_confiavel_recusado(self):
        # Cliente que só confia nas autoridades do sistema recusa o autoassinado.
        with self.assertRaises(requests.exceptions.SSLError):
            requests.get(f"{URL}/bairros", timeout=5)

    def test_varios_clientes_simultaneos(self):
        erros = []

        def cliente():
            try:
                api = ClienteAPI(URL, CERTIFICADO)
                for _ in range(5):
                    api.proximos(-16.68, -49.26)
            except Exception as e:
                erros.append(e)

        threads = [threading.Thread(target=cliente) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(erros, [])
