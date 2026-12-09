import pymupdf

doc = pymupdf.open("data/pdfs/Edital_reingresso_2027_reitificado_2.pdf")

for numero, pagina in enumerate(doc):
    texto = pagina.get_text()
    print(numero + 1)
    print("#" * 100)
    print(texto[:250])
    
    