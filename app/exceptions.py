class AeronaveNaoEncontrada(Exception):
    def __init__(self, prefixo: str):
        self.prefixo = prefixo
        super().__init__(f"Aeronave com prefixo '{prefixo}' não encontrada no RAB.")


class ErroConexao(Exception):
    def __init__(self, detail: str = ""):
        self.detail = detail
        super().__init__(f"Falha ao conectar com o site da ANAC. {detail}")


class ErroParsing(Exception):
    def __init__(self, detail: str = ""):
        self.detail = detail
        super().__init__(f"Erro ao processar dados da página. {detail}")
