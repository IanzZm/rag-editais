def dividir(texto, tamanho, sobreposicao):
    pedacos = []
    inicio = 0
    tamanho_texto = len(texto)
    while inicio < tamanho_texto:
        pedaco = texto[inicio:tamanho + inicio]
        pedacos.append(pedaco)
        inicio += tamanho - sobreposicao
    return pedacos