import pymupdf
from dividir_texto import dividir

def gerar_chunks(caminho, nome_arquivo, orgao, tipo, ano):
    chunks = []
    doc = pymupdf.open(caminho)
    for numero, pagina in enumerate(doc):
        texto = pagina.get_text()
        pedacos = dividir(texto, 500, 200)
        for pedaco in pedacos:
            chunk = {
                "texto": pedaco,
                "pagina": numero + 1,
                "nome_arquivo": nome_arquivo,
                "orgao": orgao,
                "tipo": tipo,
                "ano": ano
            }
            chunks.append(chunk)
    return chunks
