"""Regras de consulta. Não conhece HTTP nem TLS: recebe valores e devolve listas."""
import math

RAIO_TERRA_KM = 6371.0


def distancia_km(lat1, lon1, lat2, lon2) -> float:
    """Distância em linha reta pela fórmula de haversine."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * RAIO_TERRA_KM * math.asin(math.sqrt(a))


class ServicoConsulta:
    def __init__(self, pontos):
        self._pontos = pontos

    def proximos(self, lat: float, lon: float, n: int) -> list[dict]:
        resultado = []
        for p in self._pontos:
            item = p.para_dict()
            item["distancia_km"] = round(distancia_km(lat, lon, p.lat, p.lon), 2)
            resultado.append(item)
        resultado.sort(key=lambda item: item["distancia_km"])
        return resultado[:n]

    def por_bairro(self, bairro: str) -> list[dict]:
        alvo = bairro.strip().lower()
        return [p.para_dict() for p in self._pontos if p.bairro.lower() == alvo]

    def todos(self) -> list[dict]:
        return [p.para_dict() for p in self._pontos]

    def bairros(self) -> list[str]:
        return sorted({p.bairro for p in self._pontos})
