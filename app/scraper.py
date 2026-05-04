"""
Scraper para o Registro Aeronáutico Brasileiro (RAB) da ANAC.
Utiliza Playwright para renderizar a SPA e extrair os dados.
"""
import logging

from playwright.async_api import async_playwright, Page, TimeoutError as PlaywrightTimeout

from app.exceptions import AeronaveNaoEncontrada, ErroConexao, ErroParsing
from app.models import AeronaveResponse
from app.parser import (
    normalizar_prefixo,
    texto,
    mapear_dados_cadastrais,
    mapear_detalhes_tecnicos,
    mapear_operador,
    mapear_proprietario,
)

logger = logging.getLogger(__name__)

BASE_URL = "https://aeronaves.anac.gov.br/aeronaves/"
TIMEOUT_MS = 30_000


async def _extrair_tabela_chave_valor(page: Page, seletor_container: str) -> dict:
    """Extrai pares chave/valor de uma tabela dentro de um container."""
    dados: dict = {}
    try:
        linhas = await page.query_selector_all(f"{seletor_container} tr")
        for linha in linhas:
            celulas = await linha.query_selector_all("th, td")
            if len(celulas) >= 2:
                chave = texto(await celulas[0].inner_text())
                valor = texto(await celulas[1].inner_text())
                if chave:
                    dados[chave] = valor
    except Exception as exc:
        logger.debug("Erro ao extrair tabela %s: %s", seletor_container, exc)
    return dados


async def _extrair_lista_tabelas(page: Page, seletor_tab: str) -> list[dict]:
    """Extrai múltiplas tabelas de uma aba (ex.: vários operadores)."""
    resultado: list[dict] = []
    try:
        tabelas = await page.query_selector_all(f"{seletor_tab} table")
        for tabela in tabelas:
            linhas = await tabela.query_selector_all("tr")
            item: dict = {}
            for linha in linhas:
                celulas = await linha.query_selector_all("th, td")
                if len(celulas) >= 2:
                    chave = texto(await celulas[0].inner_text())
                    valor = texto(await celulas[1].inner_text())
                    if chave:
                        item[chave] = valor
            if item:
                resultado.append(item)
    except Exception as exc:
        logger.debug("Erro ao extrair lista de tabelas %s: %s", seletor_tab, exc)
    return resultado


async def _clicar_aba(page: Page, seletor: str) -> None:
    """Clica em uma aba e aguarda o conteúdo ficar visível."""
    try:
        aba = await page.query_selector(seletor)
        if aba:
            await aba.click()
            await page.wait_for_timeout(800)
    except Exception as exc:
        logger.debug("Não foi possível clicar na aba %s: %s", seletor, exc)


async def extrair_dados_aeronave(prefixo: str) -> AeronaveResponse:
    """
    Abre o site da ANAC, pesquisa o prefixo e extrai todos os dados disponíveis.

    Args:
        prefixo: Marca da aeronave (ex.: 'PP-SOV' ou 'PPSOV').

    Returns:
        AeronaveResponse com todos os campos preenchidos.

    Raises:
        AeronaveNaoEncontrada: Se o prefixo não existir no RAB.
        ErroConexao: Se não for possível acessar o site.
        ErroParsing: Se os dados não puderem ser processados.
    """
    prefixo_normalizado = normalizar_prefixo(prefixo)
    logger.info("Iniciando scraping para prefixo: %s", prefixo_normalizado)

    try:
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(
                headless=True,
                args=["--no-sandbox", "--disable-dev-shm-usage"],
            )
            context = await browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
                locale="pt-BR",
            )
            page = await context.new_page()

            # ── 1. Navegar até a página de busca ──────────────────────────
            try:
                await page.goto(BASE_URL, timeout=TIMEOUT_MS, wait_until="networkidle")
            except PlaywrightTimeout as exc:
                raise ErroConexao(f"Timeout ao carregar {BASE_URL}") from exc
            except Exception as exc:
                raise ErroConexao(str(exc)) from exc

            # ── 2. Preencher o campo de busca por marca ───────────────────
            campo_marca = await page.query_selector(
                "input[placeholder*='marca' i], "
                "input[placeholder*='prefixo' i], "
                "input[name='marca'], "
                "input[id*='marca' i], "
                "input[id*='prefixo' i]"
            )
            if campo_marca is None:
                campo_marca = await page.query_selector("input[type='text']:visible")

            if campo_marca is None:
                raise ErroParsing("Campo de busca por prefixo não encontrado na página.")

            await campo_marca.fill(prefixo_normalizado)

            # ── 3. Submeter a busca ───────────────────────────────────────
            botao = await page.query_selector(
                "button[type='submit'], "
                "button:has-text('Buscar'), "
                "button:has-text('Pesquisar'), "
                "input[type='submit']"
            )
            if botao:
                await botao.click()
            else:
                await campo_marca.press("Enter")

            # ── 4. Aguardar resultados ou mensagem de erro ────────────────
            try:
                await page.wait_for_selector(
                    ".result-card, #head-marca, #head-body, "
                    "table.table-custom, .alert-danger, "
                    "[class*='result'], [id*='result']",
                    timeout=TIMEOUT_MS,
                )
            except PlaywrightTimeout as exc:
                raise ErroConexao("Timeout aguardando resultados da busca.") from exc

            # Verifica se há mensagem de "não encontrado"
            nao_encontrado = await page.query_selector(
                ".alert-danger, .alert-warning, "
                "[class*='not-found'], [class*='nao-encontrado'], "
                "[class*='erro'], [class*='error']"
            )
            if nao_encontrado:
                msg = texto(await nao_encontrado.inner_text()) or ""
                if any(
                    p in msg.lower()
                    for p in ["não encontrad", "nao encontrad", "not found", "inexistente"]
                ):
                    raise AeronaveNaoEncontrada(prefixo_normalizado)

            # Verifica se há conteúdo de resultado
            conteudo = await page.query_selector(
                "#head-marca, #head-body, .result-card, table.table-custom"
            )
            if conteudo is None:
                raise AeronaveNaoEncontrada(prefixo_normalizado)

            # ── 5. Extrair dados cadastrais ───────────────────────────────
            raw_cadastrais: dict = {}
            raw_cadastrais.update(await _extrair_tabela_chave_valor(page, "#head-marca"))
            raw_cadastrais.update(await _extrair_tabela_chave_valor(page, "#head-body"))

            if not raw_cadastrais:
                raw_cadastrais.update(
                    await _extrair_tabela_chave_valor(page, ".result-card")
                )

            # ── 6. Aba de Operadores ──────────────────────────────────────
            await _clicar_aba(
                page,
                "#myTab a[href='#operador'], button[data-bs-target='#operador']",
            )
            raw_operadores = await _extrair_lista_tabelas(page, "#operador")

            # ── 7. Aba de Proprietários ───────────────────────────────────
            await _clicar_aba(
                page,
                "#myTab a[href='#proprietario'], button[data-bs-target='#proprietario']",
            )
            raw_proprietarios = await _extrair_lista_tabelas(page, "#proprietario")

            # ── 8. Aba de Detalhes Técnicos / Status ─────────────────────
            await _clicar_aba(
                page,
                "#myTab a[href='#status'], button[data-bs-target='#status']",
            )
            raw_status: dict = {}
            raw_status.update(await _extrair_tabela_chave_valor(page, "#status"))

            if not raw_cadastrais:
                logger.warning("Fallback: coletando todos os dados da página.")
                raw_cadastrais.update(
                    await _extrair_tabela_chave_valor(page, "body")
                )

            await browser.close()

    except (AeronaveNaoEncontrada, ErroConexao, ErroParsing):
        raise
    except Exception as exc:
        logger.exception("Erro inesperado no scraper")
        raise ErroParsing(str(exc)) from exc

    # ── 9. Montar e retornar o modelo de resposta ─────────────────────────
    merged = {**raw_cadastrais, **raw_status}
    return AeronaveResponse(
        prefixo=prefixo_normalizado,
        dados_cadastrais=mapear_dados_cadastrais(merged),
        detalhes_tecnicos=mapear_detalhes_tecnicos(merged),
        operadores=[mapear_operador(op) for op in raw_operadores],
        proprietarios=[mapear_proprietario(pr) for pr in raw_proprietarios],
    )
