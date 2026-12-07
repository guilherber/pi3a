# Consulta de Ecopontos de Goiânia (Projeto Integrador III-A)

API HTTPS (FastAPI) que informa os ecopontos mais próximos de uma coordenada, os
ecopontos de um bairro e os bairros atendidos, e um cliente de terminal que consome a API.

## Como executar

```bash
pip install -r requirements.txt

python -m servidor     # terminal 1 (gera o certificado na primeira vez)
python -m cliente      # terminal 2

python -m unittest -v  # testes
```

Com o servidor rodando, a documentação interativa fica em https://localhost:8443/docs
(o navegador vai avisar que o certificado é autoassinado; isso é esperado).

## Rotas

| Método | Rota | Parâmetros | Retorno |
|---|---|---|---|
| GET | `/ecopontos/proximos` | `lat` (-90 a 90), `lon` (-180 a 180), `n` (1 a 10, padrão 3) | ecopontos ordenados por distância |
| GET | `/ecopontos` | `bairro` | ecopontos do bairro |
| GET | `/bairros` | | lista de bairros atendidos |

Parâmetro inválido devolve **422** com a explicação do erro.

## Arquitetura

```
CLIENTE                                   SERVIDOR
interface.py   (menu)                     api.py          (rotas FastAPI, validação)
    │                                         │
api_cliente.py (requests + HTTPS) ──────► servicos.py     (haversine, filtros)
                         HTTPS (TLS)          │
                                          repositorio.py  (lê GeoJSON, só campos públicos)
                                              │
                                          dados/pontos.geojson
```

| Arquivo | Responsabilidade | Não conhece |
|---|---|---|
| `servidor/repositorio.py` | Ler o GeoJSON e filtrar campos públicos | HTTP, regras |
| `servidor/servicos.py` | Calcular distâncias e buscas | HTTP, TLS |
| `servidor/api.py` | Rotas, validação dos parâmetros, contrato da resposta | arquivo de dados |
| `servidor/certificado.py` | Gerar o certificado autoassinado | resto do sistema |
| `servidor/__main__.py` | Montar as peças e subir o HTTPS (uvicorn) | |
| `cliente/api_cliente.py` | Chamar a API com HTTPS verificando o certificado | menu |
| `cliente/interface.py` | Menu e exibição | HTTP |

## Segurança da informação

| Mecanismo | Onde | Contra o quê |
|---|---|---|
| HTTPS (TLS 1.2+) via uvicorn/`ssl` | `servidor/__main__.py` | Interceptação e alteração dos dados |
| Cliente confia só no certificado do servidor e confere o hostname | `api_cliente.py` | Servidor falso (man-in-the-middle) |
| `verify` passado em cada requisição | `api_cliente.py` | Variáveis como `REQUESTS_CA_BUNDLE` desativarem a verificação |
| HTTP sem TLS não é atendido | uvicorn | Comunicação em texto puro |
| Campos públicos em lista branca + `response_model` | `config.py`, `repositorio.py`, `api.py` | Vazamento de dados internos |
| Validação de tipo e faixa dos parâmetros (422) | `api.py` | Entradas malformadas e consultas abusivas |
| Certificado e chave fora do repositório | `.gitignore` | Publicação da chave privada |

## Testes (`python -m unittest -v`)
- `test_servicos.py`: distância, ordenação, busca por bairro.
- `test_api.py`: rotas, validação (422) e **campos internos não vazam**.
- `test_https.py`: sobe o servidor real com HTTPS e testa a **consulta segura**, **HTTP sem TLS não recebe dados**, **certificado não confiável recusado** e **10 clientes simultâneos**.

## Dados
`dados/pontos.geojson`: os cinco ecopontos permanentes de Goiânia, operados pela Comurg.
Endereços, horário e materiais: Jornal Opção (15/07/2023 e 14/07/2026). Coordenadas:
repositório público [Eduardo-Resende/Coleta-Certa](https://github.com/Eduardo-Resende/Coleta-Certa).
Devem ser confirmados com a instituição. Os campos `operador` e `fonte` ficam só no arquivo.
