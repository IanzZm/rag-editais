import os 
from dotenv import load_dotenv
from pymongo import MongoClient
from gerar_chunks import gerar_chunks

nome_arquivo = "Edital_reingresso_2027_reitificado_2.pdf"
load_dotenv()
cliente = MongoClient(os.getenv("MONGODB_URI"))
colecao = cliente["rag_editais"]["chunks"]

chunks = gerar_chunks("data/pdfs/Edital_reingresso_2027_reitificado_2.pdf", nome_arquivo , "ufrn", "reingresso", 2026)

resultado = colecao.delete_many({"nome_arquivo": nome_arquivo})
print(resultado.deleted_count)
resultado = colecao.insert_many(chunks)
print(colecao.count_documents({}))
print(resultado.inserted_ids)