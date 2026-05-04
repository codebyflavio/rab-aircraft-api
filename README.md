# RAB ANAC — API de Consulta de Aeronaves

API REST em Python para consulta de dados do **Registro Aeronáutico Brasileiro (RAB)** da ANAC.  
Dado um prefixo de aeronave, extrai e retorna em JSON: dados cadastrais, operadores, proprietários e detalhes técnicos.

---

## Tecnologias

| Camada | Tecnologia |
|---|---|
| API | [FastAPI](https://fastapi.tiangolo.com/) 0.115 |
| Scraping | [Playwright](https://playwright.dev/python/) 1.49 (Chromium headless) |
| Modelos | [Pydantic](https://docs.pydantic.dev/) v2 |
| Servidor | [Uvicorn](https://www.uvicorn.org/) |
| Testes | [pytest](https://pytest.org/) + pytest-asyncio |
| Containers | Docker + Docker Compose |

---

## Estrutura do Projeto

```
.
├── app/
│   ├── __init__.py
│   ├── main.py          # Aplicação FastAPI e endpoints
│   ├── scraper.py       # Lógica de scraping com Playwright
│   ├── models.py        # Modelos Pydantic de entrada/saída
│   └── exceptions.py    # Exceções customizadas
├── tests/
│   ├── __init__.py
│   ├── test_api.py      # Testes dos endpoints
│   ├── test_scraper.py  # Testes das funções do scraper
│   └── test_models.py   # Testes dos modelos
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pytest.ini
└── README.md
```

---

## Executando com Docker (recomendado)

### Pré-requisitos
- [Docker](https://docs.docker.com/get-docker/) instalado
- [Docker Compose](https://docs.docker.com/compose/install/) instalado

### Subir a API

```bash
docker-compose up --build
```

A API ficará disponível em **http://localhost**.

### Parar

```bash
docker-compose down
```

---

## Executando Localmente (sem Docker)

### Pré-requisitos
- Python 3.12+

### Instalação

```bash
# Instalar dependências
pip install -r requirements.txt

# Instalar o browser Chromium para o Playwright
playwright install chromium
```

### Iniciar a API

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

A API ficará disponível em **http://localhost:8000**.

---

## Endpoints

### `GET /{prefixo}`

Consulta uma aeronave pelo prefixo no RAB da ANAC.

O prefixo pode ser informado com ou sem hífen:
- `PT-MZY` ou `PTMZY`
- `PP-SOV` ou `PPSOV`

#### Exemplo de Requisição

```bash
curl http://localhost/PPSOV
```

```bash
curl http://localhost/PT-MZY
```

#### Exemplo de Resposta (200 OK)

```json
{
  "prefixo": "PPSOV",
  "dados_cadastrais": {
    "marca": "PP-SOV",
    "numero_registro": "12345",
    "fabricante": "CESSNA",
    "modelo": "172S",
    "tipo_icao": "C172",
    "numero_serie": "172S1234",
    "ano_fabricacao": "2005",
    "categoria": "Avião",
    "tipo_habilitacao": "Privado",
    "situacao": "Ativo",
    "status_aeronavegabilidade": "Válido"
  },
  "detalhes_tecnicos": {
    "pmd_kg": "1111",
    "pmd_lb": "2450",
    "assentos": "4",
    "tripulacao": "1",
    "motor": "LYCOMING IO-360-L2A",
    "quantidade_motores": "1",
    "envergadura": "11.00",
    "comprimento": "8.28",
    "velocidade_maxima": "126"
  },
  "operadores": [
    {
      "nome": "AEROCLUB DE SÃO PAULO",
      "cpf_cnpj": "00.000.000/0001-00",
      "endereco": "RUA EXEMPLO, 100",
      "municipio": "SÃO PAULO",
      "uf": "SP",
      "validade": "31/12/2025"
    }
  ],
  "proprietarios": [
    {
      "nome": "JOÃO DA SILVA",
      "cpf_cnpj": "000.000.000-00",
      "endereco": "AV. BRASIL, 200",
      "municipio": "SÃO PAULO",
      "uf": "SP"
    }
  ]
}
```

#### Respostas de Erro

| Status | Motivo |
|---|---|
| `400` | Prefixo com formato inválido |
| `404` | Aeronave não encontrada no RAB |
| `503` | Site da ANAC indisponível ou timeout |
| `500` | Erro interno ao processar os dados |

```json
{
  "error": "not_found",
  "detail": "Aeronave com prefixo 'PPXXX' não encontrada no RAB."
}
```

### `GET /`

Retorna informações básicas da API.

### `GET /docs`

Documentação interativa Swagger UI.

### `GET /redoc`

Documentação ReDoc.

---

## Prefixos de Teste

```
PPSOV   PRTVG   PTCQV   PUPEZ
PTTED   PTPRU   PTPFG   PUTAP
PTOBX   PTKOW   PRELA   PTVFG
PTVZX   PUTDG   PUGFL   PUYAZ
PUNXY   PPIPM   PUBTZ   PRZJL
```

---

## Rodando os Testes

```bash
# Testes unitários (não requerem conexão com a ANAC)
pytest

# Com cobertura detalhada
pytest -v
```

---

## Fonte dos Dados

- **Site oficial:** https://aeronaves.anac.gov.br/aeronaves/
- **Órgão:** ANAC — Agência Nacional de Aviação Civil
