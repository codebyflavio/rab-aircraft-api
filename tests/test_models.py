"""Testes unitários para os modelos Pydantic."""
import pytest
from app.models import (
    AeronaveResponse,
    DadosCadastrais,
    DetalhesTecnicos,
    Operador,
    Proprietario,
)


def test_dados_cadastrais_todos_opcionais():
    """Deve instanciar sem nenhum campo obrigatório."""
    d = DadosCadastrais()
    assert d.marca is None
    assert d.fabricante is None


def test_dados_cadastrais_com_valores():
    d = DadosCadastrais(
        marca="PPSOV",
        fabricante="CESSNA",
        modelo="172S",
        ano_fabricacao="2005",
        categoria="Avião",
    )
    assert d.marca == "PPSOV"
    assert d.fabricante == "CESSNA"
    assert d.ano_fabricacao == "2005"


def test_detalhes_tecnicos_opcionais():
    d = DetalhesTecnicos()
    assert d.pmd_kg is None
    assert d.assentos is None


def test_detalhes_tecnicos_com_valores():
    d = DetalhesTecnicos(pmd_kg="1111", assentos="4", motor="LYCOMING")
    assert d.pmd_kg == "1111"
    assert d.assentos == "4"


def test_operador_opcionais():
    op = Operador()
    assert op.nome is None
    assert op.cpf_cnpj is None


def test_proprietario_opcionais():
    pr = Proprietario()
    assert pr.nome is None


def test_aeronave_response_serializa_json():
    resp = AeronaveResponse(
        prefixo="PPSOV",
        dados_cadastrais=DadosCadastrais(marca="PPSOV", fabricante="CESSNA"),
        detalhes_tecnicos=DetalhesTecnicos(pmd_kg="1111"),
        operadores=[Operador(nome="FULANO DE TAL")],
        proprietarios=[Proprietario(nome="EMPRESA LTDA")],
    )
    data = resp.model_dump()
    assert data["prefixo"] == "PPSOV"
    assert data["dados_cadastrais"]["marca"] == "PPSOV"
    assert data["operadores"][0]["nome"] == "FULANO DE TAL"
    assert data["proprietarios"][0]["nome"] == "EMPRESA LTDA"
    assert data["detalhes_tecnicos"]["pmd_kg"] == "1111"


def test_aeronave_response_lista_vazia():
    resp = AeronaveResponse(
        prefixo="PTTED",
        dados_cadastrais=DadosCadastrais(),
        detalhes_tecnicos=DetalhesTecnicos(),
        operadores=[],
        proprietarios=[],
    )
    assert resp.operadores == []
    assert resp.proprietarios == []
