import os 
from pymongo import MongoClient
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()
cliente = MongoClient(os.getenv("MONGODB_URI"))
colecao = cliente["rag_editais"]["chunks"]

modelo = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

vetor_pergunta = modelo.encode("Quando são as inscrições?")
vetor_pergunta = vetor_pergunta.tolist()

pipeline = [
    {
        "$vectorSearch": {
            "index": "indice_vetorial",
            "path": "vetor",
            "queryVector": vetor_pergunta,
            "numCandidates": 100,
            "limit": 5,
            "filter": {"orgao": "git add buscar.py"}
            
        }
    },
    {
        "$project": {
            "nome_arquivo": 1,
            "texto": 1,
            "pagina": 1,
            "nota": {"$meta": "vectorSearchScore"}
        }
    }
]

resultados = colecao.aggregate(pipeline)

for resultado in resultados:
    print(resultado["pagina"], resultado["nota"], resultado["texto"][:200], resultado["nome_arquivo"])
