"""Ponto de entrada: `python -m cliente`."""
import os

from cliente.api_cliente import ClienteAPI
from cliente.interface import executar

URL = os.getenv("PI_URL", "https://localhost:8443")  # host precisa bater com o certificado
CERTIFICADO = os.getenv("PI_CERT", "certs/cert.pem")

executar(ClienteAPI(URL, CERTIFICADO))
