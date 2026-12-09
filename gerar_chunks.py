import pymupdf
from dividir_texto import dividir

def gerar_chunks(caminho, nome_arquivo, orgao, tipo, ano):
    chunks = []
    doc = pymupdf.open(caminho)
    for numero, pagina in enumerate(doc):
        texto = pagina.get_text()
        pedacos = dividir(texto, 800, 150)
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


teste =  gerar_chunks("data/pdfs/Edital_reingresso_2027_reitificado_2.pdf","Edital_reingresso_2027_reitificado_2.pdf", "UFRN", "Informativo", 2026)

print(teste)