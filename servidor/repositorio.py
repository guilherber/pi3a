"""Camada de dados: lê o GeoJSON e expõe apenas os campos públicos."""
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Ponto:
    nome: str
    bairro: str
    endereco: str
    horario: str
    aceita: tuple
    lat: float
    lon: float

    def para_dict(self) -> dict:
        d = self.__dict__.copy()
        d["aceita"] = list(self.aceita)
        return d


def carregar_pontos(caminho: str, campos_publicos: tuple) -> list:
    with open(caminho, encoding="utf-8") as f:
        geo = json.load(f)

    pontos = []
    for feature in geo["features"]:
        lon, lat = feature["geometry"]["coordinates"]  # GeoJSON usa [lon, lat]
        props = {c: feature["properties"].get(c) for c in campos_publicos}
        props["aceita"] = tuple(props.get("aceita") or ())
        pontos.append(Ponto(lat=lat, lon=lon, **props))
    return pontos
