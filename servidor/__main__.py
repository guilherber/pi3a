"""Ponto de entrada: `python -m servidor`. Só monta as peças e sobe o HTTPS."""
import uvicorn

from servidor import config
from servidor.api import criar_app
from servidor.certificado import garantir_certificado
from servidor.repositorio import carregar_pontos
from servidor.servicos import ServicoConsulta

garantir_certificado(config.CERTIFICADO, config.CHAVE)
pontos = carregar_pontos(config.ARQUIVO_DADOS, config.CAMPOS_PUBLICOS)
app = criar_app(ServicoConsulta(pontos))

print(f"{len(pontos)} ecopontos carregados. Documentação: https://localhost:{config.PORTA}/docs")
uvicorn.run(
    app, host=config.HOST, port=config.PORTA,
    ssl_certfile=config.CERTIFICADO, ssl_keyfile=config.CHAVE,
)
