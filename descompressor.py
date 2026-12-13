from constantes import LIMITE, PRIMEIRO_CODIGO, RESET
from formato import ErroFormato


def descomprimir(codigos, estrategia=RESET, rastro=None):
    if not codigos:
        return b""

    tabela = [bytes([i]) for i in range(PRIMEIRO_CODIGO)]
    aprender = tabela.append
    saida = bytearray()
    proximo = PRIMEIRO_CODIGO

    entrada = iter(codigos)
    k_anterior = next(entrada)
    if k_anterior >= PRIMEIRO_CODIGO:
        raise ErroFormato(f"primeiro código ({k_anterior}) não é um byte")
    anterior = tabela[k_anterior]
    saida += anterior
    if rastro:
        rastro.passo(k_anterior, anterior, None)

    for k in entrada:
        if k < proximo:
            atual = tabela[k]
        elif k == proximo and proximo < LIMITE:
            atual = anterior + anterior[:1]
        else:
            raise ErroFormato(f"código {k} lido antes de existir no dicionário")
        saida += atual

        if proximo < LIMITE:
            aprender(anterior + atual[:1])
            if rastro:
                rastro.passo(k, atual, (proximo, k_anterior, atual[0]))
            proximo += 1
            if proximo == LIMITE:
                if estrategia == RESET:
                    del tabela[PRIMEIRO_CODIGO:]
                    proximo = PRIMEIRO_CODIGO
                if rastro:
                    rastro.cheio(estrategia)
        elif rastro:
            rastro.passo(k, atual, None)
        anterior = atual
        k_anterior = k

    return bytes(saida)
