import os
from dotenv import load_dotenv
from pymongo import MongoClient
from gerar_chunks import gerar_chunks
from sentence_transformers import SentenceTransformer

load_dotenv()
cliente = MongoClient(os.getenv("MONGODB_URI"))
colecao = cliente["rag_editais"]["chunks"]
modelo = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

def indexar_pdf(caminho, nome, orgao, tipo, ano):
    chunks = gerar_chunks(caminho, nome, orgao, tipo, ano)

    for chunk in chunks:
        vetor = modelo.encode(chunk["texto"])
        vetor = vetor.tolist()
        chunk["vetor"] = vetor

    apagados = colecao.delete_many({"nome_arquivo": nome})
    colecao.insert_many(chunks)
    print(nome, "- apagados:", apagados.deleted_count, "- inseridos:", len(chunks))


indexar_pdf(
    "data/pdfs/Edital_reingresso_2027_reitificado_2.pdf",
    "Edital_reingresso_2027_reitificado_2.pdf",
    "ufrn",
    "reingresso",
    2026,
)

indexar_pdf(
    "data/pdfs/Edital_001_2026_Acer_AEI_price.pdf",
    "Edital_001_2026_Acer_AEI_price.pdf",
    "imd",
    "bolsa",
    2026,
)

print("Total no banco:", colecao.count_documents({}))
