from constantes import LIMITE, PRIMEIRO_CODIGO, RESET


def comprimir(dados, estrategia=RESET, rastro=None):
    codigos = []
    if not dados:
        return codigos

    dicionario = {}
    buscar = dicionario.get
    emitir = codigos.append
    proximo = PRIMEIRO_CODIGO
    entrada = iter(dados)
    w = next(entrada)

    for c in entrada:
        chave = (w << 8) | c
        codigo = buscar(chave)
        if codigo is not None:
            w = codigo
            continue

        emitir(w)
        if proximo < LIMITE:
            dicionario[chave] = proximo
            if rastro:
                rastro.passo(w, (proximo, w, c))
            proximo += 1
            if proximo == LIMITE:
                if estrategia == RESET:
                    dicionario.clear()
                    proximo = PRIMEIRO_CODIGO
                if rastro:
                    rastro.cheio(estrategia)
        elif rastro:
            rastro.passo(w, None)
        w = c

    emitir(w)
    if rastro:
        rastro.passo(w, None)
    return codigos
