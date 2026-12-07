"""Camada HTTP: rotas da API. Só traduz requisições em chamadas ao serviço."""
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

_MAPA_HTML = Path(__file__).parent / "static" / "mapa.html"


class Ecoponto(BaseModel):
    """Contrato da resposta: só estes campos saem do servidor."""
    nome: str
    bairro: str
    endereco: str
    horario: str
    aceita: list[str]
    lat: float
    lon: float
    distancia_km: float | None = None


def criar_app(servico) -> FastAPI:
    app = FastAPI(title="Consulta de Ecopontos de Goiânia")

    @app.get("/ecopontos/proximos", response_model=list[Ecoponto])
    def proximos(
        lat: float = Query(ge=-90, le=90),
        lon: float = Query(ge=-180, le=180),
        n: int = Query(3, ge=1, le=10),
    ):
        return servico.proximos(lat, lon, n)

    @app.get("/ecopontos", response_model=list[Ecoponto])
    def por_bairro(bairro: str = Query(min_length=1, max_length=100)):
        return servico.por_bairro(bairro)

    @app.get("/ecopontos/todos", response_model=list[Ecoponto])
    def todos():
        return servico.todos()

    @app.get("/bairros", response_model=list[str])
    def bairros():
        return servico.bairros()

    @app.get("/mapa", response_class=HTMLResponse)
    def mapa():
        return _MAPA_HTML.read_text(encoding="utf-8")

    return app
