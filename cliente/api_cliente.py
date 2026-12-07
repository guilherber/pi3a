"""Acesso à API via HTTPS. Só confia no certificado do nosso servidor."""
import requests


class ErroConsulta(Exception):
    pass


class ClienteAPI:
    def __init__(self, url_base: str, certificado_confiavel: str):
        self._url = url_base.rstrip("/")
        self._certificado = certificado_confiavel
        self._sessao = requests.Session()

    def _get(self, caminho: str, **params):
        # verify em cada chamada: valida certificado e hostname, e não pode ser
        # sobrescrito por variáveis de ambiente como REQUESTS_CA_BUNDLE.
        resp = self._sessao.get(f"{self._url}{caminho}", params=params, timeout=10,
                                verify=self._certificado)
        if resp.status_code == 422:  # parâmetro inválido, recusado pela API
            detalhe = resp.json()["detail"][0]
            raise ErroConsulta(f"{detalhe['loc'][-1]}: {detalhe['msg']}")
        resp.raise_for_status()
        return resp.json()

    def proximos(self, lat, lon, n=3):
        return self._get("/ecopontos/proximos", lat=lat, lon=lon, n=n)

    def por_bairro(self, bairro):
        return self._get("/ecopontos", bairro=bairro)

    def bairros(self):
        return self._get("/bairros")
