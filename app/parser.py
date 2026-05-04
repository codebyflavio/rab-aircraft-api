"""
Funções puras de parsing e mapeamento de dados — sem dependência de Playwright.
"""
import re
from typing import Optional

from app.models import DadosCadastrais, DetalhesTecnicos, Operador, Proprietario


def normalizar_prefixo(prefixo: str) -> str:
    """Remove hífens/espaços e converte para maiúsculas: 'PT-MZY' -> 'PTMZY'."""
    return re.sub(r"[-\s]", "", prefixo).upper()


def texto(value: Optional[str]) -> Optional[str]:
    """Limpa espaços extras e retorna None se vazio."""
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned if cleaned else None


def mapear_dados_cadastrais(raw: dict) -> DadosCadastrais:
    mapa = {
        "marca": ["Marca", "Marcas", "Prefixo"],
        "numero_registro": ["Número de Registro", "Nr. Registro", "Registro"],
        "fabricante": ["Fabricante"],
        "modelo": ["Modelo"],
        "tipo_icao": ["Tipo ICAO", "ICAO"],
        "numero_serie": ["Número de Série", "Nr. Série", "Nº de Série"],
        "ano_fabricacao": ["Ano de Fabricação", "Ano Fabricação", "Ano"],
        "categoria": ["Categoria"],
        "tipo_habilitacao": ["Tipo de Habilitação", "Habilitação", "Tipo Habilitação"],
        "situacao": ["Situação"],
        "status_aeronavegabilidade": [
            "Status Aeronavegabilidade",
            "Aeronavegabilidade",
            "Status",
        ],
    }
    kwargs: dict = {}
    for campo, chaves in mapa.items():
        for chave in chaves:
            if chave in raw:
                kwargs[campo] = raw[chave]
                break
    return DadosCadastrais(**kwargs)


def mapear_detalhes_tecnicos(raw: dict) -> DetalhesTecnicos:
    mapa = {
        "pmd_kg": ["PMD (kg)", "PMD Kg", "PMD(kg)", "Peso Máximo de Decolagem (kg)"],
        "pmd_lb": ["PMD (lb)", "PMD Lb", "PMD(lb)"],
        "assentos": ["Assentos", "Nº de Assentos", "Número de Assentos"],
        "tripulacao": ["Tripulação", "Nº de Tripulantes"],
        "motor": ["Motor", "Tipo de Motor"],
        "quantidade_motores": ["Quantidade de Motores", "Qtd. Motores", "Motores"],
        "envergadura": ["Envergadura (m)", "Envergadura"],
        "comprimento": ["Comprimento (m)", "Comprimento"],
        "velocidade_maxima": ["Velocidade Máxima (kt)", "Velocidade Máxima"],
    }
    kwargs: dict = {}
    for campo, chaves in mapa.items():
        for chave in chaves:
            if chave in raw:
                kwargs[campo] = raw[chave]
                break
    return DetalhesTecnicos(**kwargs)


def mapear_operador(raw: dict) -> Operador:
    mapa = {
        "nome": ["Nome", "Operador", "Razão Social"],
        "cpf_cnpj": ["CPF/CNPJ", "CPF / CNPJ", "CNPJ", "CPF"],
        "endereco": ["Endereço", "Logradouro"],
        "municipio": ["Município", "Cidade"],
        "uf": ["UF", "Estado"],
        "validade": ["Validade", "Válido até", "Validade da Autorização"],
    }
    kwargs: dict = {}
    for campo, chaves in mapa.items():
        for chave in chaves:
            if chave in raw:
                kwargs[campo] = raw[chave]
                break
    return Operador(**kwargs)


def mapear_proprietario(raw: dict) -> Proprietario:
    mapa = {
        "nome": ["Nome", "Proprietário", "Razão Social"],
        "cpf_cnpj": ["CPF/CNPJ", "CPF / CNPJ", "CNPJ", "CPF"],
        "endereco": ["Endereço", "Logradouro"],
        "municipio": ["Município", "Cidade"],
        "uf": ["UF", "Estado"],
    }
    kwargs: dict = {}
    for campo, chaves in mapa.items():
        for chave in chaves:
            if chave in raw:
                kwargs[campo] = raw[chave]
                break
    return Proprietario(**kwargs)
