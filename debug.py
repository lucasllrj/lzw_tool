from constantes import LIMITE, PRIMEIRO_CODIGO, RESET

MAX_EXIBIDO = 24


def legivel(sequencia):
    texto = "".join(chr(b) if 33 <= b <= 126 else f"\\x{b:02X}" for b in sequencia[:MAX_EXIBIDO])
    if len(sequencia) > MAX_EXIBIDO:
        texto += f"...({len(sequencia)} bytes)"
    return texto


def _aviso_cheio(estrategia):
    if estrategia == RESET:
        return f"dicionário cheio ({LIMITE} entradas): reset, próximo código volta a {PRIMEIRO_CODIGO}"
    return f"dicionário cheio ({LIMITE} entradas): congelado"


class _Rastro:
    def __init__(self, colunas):
        self.tabela = [bytes([i]) for i in range(PRIMEIRO_CODIGO)]
        self.n = 0
        print(colunas)

    def _entrada(self, nova):
        if not nova:
            return "-"
        codigo, prefixo, byte = nova
        sequencia = self.tabela[prefixo] + bytes([byte])
        self.tabela.append(sequencia)
        return f"{codigo} = ({prefixo}, '{legivel(bytes([byte]))}') \"{legivel(sequencia)}\""

    def cheio(self, estrategia):
        if estrategia == RESET:
            del self.tabela[PRIMEIRO_CODIGO:]
        print(f"{'':>6}  *** {_aviso_cheio(estrategia)}")


class RastroCompressao(_Rastro):
    def __init__(self):
        super().__init__(f"{'passo':>6}  {'string':<20}  {'emite':>5}  nova entrada")

    def passo(self, w, nova):
        self.n += 1
        texto = legivel(self.tabela[w])
        print(f"{self.n:>6}  {texto:<20}  {w:>5}  {self._entrada(nova)}")


class RastroDescompressao(_Rastro):
    def __init__(self):
        super().__init__(f"{'passo':>6}  {'lido':>5}  {'string':<20}  nova entrada")

    def passo(self, k, atual, nova):
        self.n += 1
        marca = "  (KwKwK)" if nova and k == nova[0] else ""
        print(f"{self.n:>6}  {k:>5}  {legivel(atual):<20}  {self._entrada(nova)}{marca}")
