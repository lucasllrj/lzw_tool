from formato import ErroFormato


def empacotar(codigos):
    pares = len(codigos) // 2
    a = codigos[0:2 * pares:2]
    b = codigos[1:2 * pares:2]
    saida = bytearray(3 * pares)
    saida[0::3] = bytes([x >> 4 for x in a])
    saida[1::3] = bytes([((x & 0xF) << 4) | (y >> 8) for x, y in zip(a, b)])
    saida[2::3] = bytes([y & 0xFF for y in b])
    if len(codigos) % 2:
        ultimo = codigos[-1]
        saida += bytes([ultimo >> 4, (ultimo & 0xF) << 4])
    return bytes(saida)


def desempacotar(dados):
    trios = len(dados) // 3
    sobra = len(dados) % 3
    if sobra == 1:
        raise ErroFormato("número de bytes de dados incompatível com códigos de 12 bits")
    x = dados[0:3 * trios:3]
    y = dados[1:3 * trios:3]
    z = dados[2:3 * trios:3]
    codigos = [0] * (2 * trios)
    codigos[0::2] = [(p << 4) | (q >> 4) for p, q in zip(x, y)]
    codigos[1::2] = [((q & 0xF) << 8) | r for q, r in zip(y, z)]
    if sobra == 2:
        p, q = dados[-2], dados[-1]
        if q & 0xF:
            raise ErroFormato("bits de preenchimento diferentes de zero")
        codigos.append((p << 4) | (q >> 4))
    return codigos
