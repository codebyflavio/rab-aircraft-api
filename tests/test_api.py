"""Testes de integração para os endpoints da API."""
import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.models import AeronaveResponse, DadosCadastrais, DetalhesTecnicos, Operador, Proprietario
from app.exceptions import AeronaveNaoEncontrada, ErroConexao, ErroParsing


_AERONAVE_MOCK = AeronaveResponse(
    prefixo="PPSOV",
    dados_cadastrais=DadosCadastrais(
        marca="PPSOV",
        fabricante="CESSNA",
        modelo="172S",
        ano_fabricacao="2005",
        categoria="Avião",
        situacao="Ativo",
    ),
    detalhes_tecnicos=DetalhesTecnicos(pmd_kg="1111", assentos="4"),
    operadores=[Operador(nome="AEROCLUB SP", uf="SP")],
    proprietarios=[Proprietario(nome="JOAO SILVA", uf="SP")],
)


@pytest.mark.asyncio
async def test_root_retorna_info():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.get("/")
    assert resp.status_code == 200
    data = resp.json()
    assert "service" in data
    assert "usage" in data


@pytest.mark.asyncio
async def test_consulta_prefixo_valido():
    with patch("app.main.extrair_dados_aeronave", new_callable=AsyncMock) as mock_scraper:
        mock_scraper.return_value = _AERONAVE_MOCK
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get("/PPSOV")

    assert resp.status_code == 200
    data = resp.json()
    assert data["prefixo"] == "PPSOV"
    assert data["dados_cadastrais"]["marca"] == "PPSOV"
    assert data["dados_cadastrais"]["fabricante"] == "CESSNA"
    assert data["detalhes_tecnicos"]["pmd_kg"] == "1111"
    assert len(data["operadores"]) == 1
    assert len(data["proprietarios"]) == 1


@pytest.mark.asyncio
async def test_consulta_prefixo_com_hifen():
    with patch("app.main.extrair_dados_aeronave", new_callable=AsyncMock) as mock_scraper:
        mock_scraper.return_value = _AERONAVE_MOCK
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get("/PP-SOV")

    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_consulta_prefixo_nao_encontrado():
    with patch("app.main.extrair_dados_aeronave", new_callable=AsyncMock) as mock_scraper:
        mock_scraper.side_effect = AeronaveNaoEncontrada("PPXXX")
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get("/PPXXX")

    assert resp.status_code == 404
    data = resp.json()
    assert data["error"] == "not_found"
    assert "PPXXX" in data["detail"]


@pytest.mark.asyncio
async def test_consulta_erro_conexao():
    with patch("app.main.extrair_dados_aeronave", new_callable=AsyncMock) as mock_scraper:
        mock_scraper.side_effect = ErroConexao("Site fora do ar")
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get("/PPSOV")

    assert resp.status_code == 503
    data = resp.json()
    assert data["error"] == "connection_error"


@pytest.mark.asyncio
async def test_consulta_erro_parsing():
    with patch("app.main.extrair_dados_aeronave", new_callable=AsyncMock) as mock_scraper:
        mock_scraper.side_effect = ErroParsing("Estrutura inesperada")
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get("/PPSOV")

    assert resp.status_code == 500
    data = resp.json()
    assert data["error"] == "parsing_error"


@pytest.mark.asyncio
async def test_consulta_prefixo_invalido_curto():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.get("/X")

    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_consulta_prefixo_invalido_caracteres():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.get("/12-ABC")

    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_docs_disponiveis():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.get("/docs")
    assert resp.status_code == 200
