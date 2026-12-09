import os
from dotenv import load_dotenv
from pymongo import MongoClient
from gerar_chunks import gerar_chunks
from sentence_transformers import SentenceTransformer

nome_arquivo = "Edital_reingresso_2027_reitificado_2.pdf"
load_dotenv()
cliente = MongoClient(os.getenv("MONGODB_URI"))
colecao = cliente["rag_editais"]["chunks"]

chunks = gerar_chunks(
    "data/pdfs/Edital_reingresso_2027_reitificado_2.pdf",
    nome_arquivo,
    "ufrn",
    "reingresso",
    2026,
)

modelo = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

for chunk in chunks:
    vetor = modelo.encode(chunk["texto"])
    vetor = vetor.tolist()
    chunk["vetor"] = vetor


resultado = colecao.delete_many({"nome_arquivo": nome_arquivo})
print(resultado.deleted_count)
resultado = colecao.insert_many(chunks)
print(colecao.count_documents({}))
print(resultado.inserted_ids)
