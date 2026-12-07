"""Configurações do servidor (sobrescrevíveis por variáveis de ambiente)."""
import os

HOST = os.getenv("PI_HOST", "127.0.0.1")
PORTA = int(os.getenv("PI_PORTA", "8443"))
ARQUIVO_DADOS = os.getenv("PI_DADOS", "dados/pontos.geojson")
CERTIFICADO = os.getenv("PI_CERT", "certs/cert.pem")
CHAVE = os.getenv("PI_CHAVE", "certs/key.pem")

# Únicos atributos lidos do GeoJSON. Qualquer outro campo (operador, fonte...)
# fica só no arquivo e nunca chega ao cliente.
CAMPOS_PUBLICOS = ("nome", "bairro", "endereco", "horario", "aceita")
