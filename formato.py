import struct

from constantes import CONGELAR, LARGURA, RESET

MAGICO = b"LZW"
VERSAO = 1
_CABECALHO = struct.Struct(">3sBBBQ")
TAMANHO_CABECALHO = _CABECALHO.size


class ErroFormato(Exception):
    pass


def montar_cabecalho(estrategia, tamanho_original):
    return _CABECALHO.pack(MAGICO, VERSAO, LARGURA, estrategia, tamanho_original)


def ler_cabecalho(dados):
    if len(dados) < TAMANHO_CABECALHO:
        raise ErroFormato("arquivo menor que o cabeçalho")
    magico, versao, largura, estrategia, tamanho = _CABECALHO.unpack_from(dados)
    if magico != MAGICO:
        raise ErroFormato("identificador 'LZW' ausente")
    if versao != VERSAO:
        raise ErroFormato(f"versão {versao} não suportada")
    if largura != LARGURA:
        raise ErroFormato(f"largura de {largura} bits não suportada")
    if estrategia not in (CONGELAR, RESET):
        raise ErroFormato(f"estratégia {estrategia} desconhecida")
    return estrategia, tamanho
