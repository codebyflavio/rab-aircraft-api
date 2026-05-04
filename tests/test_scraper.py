"""Testes unitários para as funções de parsing."""
import pytest
from app.parser import (
    normalizar_prefixo,
    texto,
    mapear_dados_cadastrais,
    mapear_detalhes_tecnicos,
    mapear_operador,
    mapear_proprietario,
)
from app.models import DadosCadastrais, DetalhesTecnicos, Operador, Proprietario


# ── normalizar_prefixo ────────────────────────────────────────────────────

def test_normalizar_prefixo_com_hifen():
    assert normalizar_prefixo("PT-MZY") == "PTMZY"


def test_normalizar_prefixo_sem_hifen():
    assert normalizar_prefixo("PPSOV") == "PPSOV"


def test_normalizar_prefixo_minusculas():
    assert normalizar_prefixo("pp-sov") == "PPSOV"


def test_normalizar_prefixo_com_espaco():
    assert normalizar_prefixo("PT MZY") == "PTMZY"


# ── texto ─────────────────────────────────────────────────────────────────

def test_texto_limpa_espacos():
    assert texto("  CESSNA  ") == "CESSNA"


def test_texto_retorna_none_para_vazio():
    assert texto("") is None
    assert texto("   ") is None


def test_texto_retorna_none_para_none():
    assert texto(None) is None


def test_texto_preserva_conteudo():
    assert texto("Avião Monomotor") == "Avião Monomotor"


# ── mapear_dados_cadastrais ───────────────────────────────────────────────

def test_mapear_dados_cadastrais_chaves_padrao():
    raw = {
        "Marca": "PPSOV",
        "Fabricante": "CESSNA",
        "Modelo": "172S",
        "Ano de Fabricação": "2005",
        "Categoria": "Avião",
        "Situação": "Ativo",
    }
    d = mapear_dados_cadastrais(raw)
    assert d.marca == "PPSOV"
    assert d.fabricante == "CESSNA"
    assert d.modelo == "172S"
    assert d.ano_fabricacao == "2005"
    assert d.categoria == "Avião"
    assert d.situacao == "Ativo"


def test_mapear_dados_cadastrais_chaves_alternativas():
    raw = {
        "Marcas": "PTTED",
        "Nr. Série": "12345",
        "Habilitação": "Privado",
    }
    d = mapear_dados_cadastrais(raw)
    assert d.marca == "PTTED"
    assert d.numero_serie == "12345"
    assert d.tipo_habilitacao == "Privado"


def test_mapear_dados_cadastrais_dict_vazio():
    d = mapear_dados_cadastrais({})
    assert isinstance(d, DadosCadastrais)
    assert d.marca is None


# ── mapear_detalhes_tecnicos ──────────────────────────────────────────────

def test_mapear_detalhes_tecnicos():
    raw = {
        "PMD (kg)": "1111",
        "Assentos": "4",
        "Motor": "LYCOMING IO-360",
        "Quantidade de Motores": "1",
    }
    d = mapear_detalhes_tecnicos(raw)
    assert d.pmd_kg == "1111"
    assert d.assentos == "4"
    assert d.motor == "LYCOMING IO-360"
    assert d.quantidade_motores == "1"


def test_mapear_detalhes_tecnicos_dict_vazio():
    d = mapear_detalhes_tecnicos({})
    assert isinstance(d, DetalhesTecnicos)
    assert d.pmd_kg is None


# ── mapear_operador ───────────────────────────────────────────────────────

def test_mapear_operador():
    raw = {
        "Nome": "AEROCLUB LTDA",
        "CPF/CNPJ": "00.000.000/0001-00",
        "Município": "São Paulo",
        "UF": "SP",
    }
    op = mapear_operador(raw)
    assert op.nome == "AEROCLUB LTDA"
    assert op.cpf_cnpj == "00.000.000/0001-00"
    assert op.municipio == "São Paulo"
    assert op.uf == "SP"


def test_mapear_operador_vazio():
    op = mapear_operador({})
    assert isinstance(op, Operador)
    assert op.nome is None


# ── mapear_proprietario ───────────────────────────────────────────────────

def test_mapear_proprietario():
    raw = {
        "Nome": "JOÃO DA SILVA",
        "CPF/CNPJ": "000.000.000-00",
        "UF": "MG",
    }
    pr = mapear_proprietario(raw)
    assert pr.nome == "JOÃO DA SILVA"
    assert pr.uf == "MG"


def test_mapear_proprietario_vazio():
    pr = mapear_proprietario({})
    assert isinstance(pr, Proprietario)
    assert pr.nome is None
