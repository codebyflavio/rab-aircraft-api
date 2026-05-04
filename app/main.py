"""
API FastAPI para consulta de aeronaves no Registro Aeronáutico Brasileiro (RAB).
"""
import logging
import re

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from app.exceptions import AeronaveNaoEncontrada, ErroConexao, ErroParsing
from app.models import AeronaveResponse, ErrorResponse
from app.scraper import extrair_dados_aeronave

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(
    title="RAB ANAC — Consulta de Aeronaves",
    description=(
        "API para consulta de dados do Registro Aeronáutico Brasileiro (RAB) da ANAC. "
        "Extrai dados cadastrais, operadores, proprietários e detalhes técnicos."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

_PREFIXO_REGEX = re.compile(r"^[A-Za-z]{2}[-]?[A-Za-z0-9]{2,4}$")


@app.exception_handler(AeronaveNaoEncontrada)
async def handler_nao_encontrada(request: Request, exc: AeronaveNaoEncontrada):
    return JSONResponse(
        status_code=404,
        content=ErrorResponse(
            error="not_found",
            detail=str(exc),
        ).model_dump(),
    )


@app.exception_handler(ErroConexao)
async def handler_conexao(request: Request, exc: ErroConexao):
    return JSONResponse(
        status_code=503,
        content=ErrorResponse(
            error="connection_error",
            detail=str(exc),
        ).model_dump(),
    )


@app.exception_handler(ErroParsing)
async def handler_parsing(request: Request, exc: ErroParsing):
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="parsing_error",
            detail=str(exc),
        ).model_dump(),
    )


@app.get("/", include_in_schema=False)
async def root():
    return {
        "service": "RAB ANAC — Consulta de Aeronaves",
        "version": "1.0.0",
        "usage": "GET /{prefixo}  (ex.: /PT-MZY ou /PTMZY)",
        "docs": "/docs",
    }


@app.get(
    "/{prefixo}",
    response_model=AeronaveResponse,
    responses={
        200: {"description": "Dados da aeronave encontrados."},
        400: {"model": ErrorResponse, "description": "Prefixo inválido."},
        404: {"model": ErrorResponse, "description": "Prefixo não encontrado no RAB."},
        503: {"model": ErrorResponse, "description": "Site da ANAC indisponível."},
        500: {"model": ErrorResponse, "description": "Erro interno ao processar dados."},
    },
    summary="Consultar aeronave por prefixo",
    description=(
        "Recebe um prefixo de aeronave (ex.: `PT-MZY` ou `PTMZY`) e retorna "
        "os dados completos do RAB: cadastro, operadores, proprietários e detalhes técnicos."
    ),
)
async def consultar_aeronave(prefixo: str) -> AeronaveResponse:
    if not _PREFIXO_REGEX.match(prefixo):
        raise HTTPException(
            status_code=400,
            detail=f"Prefixo '{prefixo}' inválido. Use o formato PP-XXX ou PPXXX.",
        )
    return await extrair_dados_aeronave(prefixo)
