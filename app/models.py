from typing import Optional
from pydantic import BaseModel


class DadosCadastrais(BaseModel):
    marca: Optional[str] = None
    numero_registro: Optional[str] = None
    fabricante: Optional[str] = None
    modelo: Optional[str] = None
    tipo_icao: Optional[str] = None
    numero_serie: Optional[str] = None
    ano_fabricacao: Optional[str] = None
    categoria: Optional[str] = None
    tipo_habilitacao: Optional[str] = None
    situacao: Optional[str] = None
    status_aeronavegabilidade: Optional[str] = None


class DetalhesTecnicos(BaseModel):
    pmd_kg: Optional[str] = None
    pmd_lb: Optional[str] = None
    assentos: Optional[str] = None
    tripulacao: Optional[str] = None
    motor: Optional[str] = None
    quantidade_motores: Optional[str] = None
    envergadura: Optional[str] = None
    comprimento: Optional[str] = None
    velocidade_maxima: Optional[str] = None


class Operador(BaseModel):
    nome: Optional[str] = None
    cpf_cnpj: Optional[str] = None
    endereco: Optional[str] = None
    municipio: Optional[str] = None
    uf: Optional[str] = None
    validade: Optional[str] = None


class Proprietario(BaseModel):
    nome: Optional[str] = None
    cpf_cnpj: Optional[str] = None
    endereco: Optional[str] = None
    municipio: Optional[str] = None
    uf: Optional[str] = None


class AeronaveResponse(BaseModel):
    prefixo: str
    dados_cadastrais: DadosCadastrais
    detalhes_tecnicos: DetalhesTecnicos
    operadores: list[Operador]
    proprietarios: list[Proprietario]


class ErrorResponse(BaseModel):
    error: str
    detail: str
