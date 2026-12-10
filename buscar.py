import os 
from pymongo import MongoClient
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from google import genai

load_dotenv()
cliente = MongoClient(os.getenv("MONGODB_URI"))
colecao = cliente["rag_editais"]["chunks"]

modelo = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
pergunta = "qual o auxilio da bolsa transporte"
vetor_pergunta = modelo.encode(pergunta)
vetor_pergunta = vetor_pergunta.tolist()

pipeline = [
    {
        "$vectorSearch": {
            "index": "indice_vetorial",
            "path": "vetor",
            "queryVector": vetor_pergunta,
            "numCandidates": 100,
            "limit": 5,
            "filter": {"orgao": "imd"}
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

contexto = ""
for resultado in resultados:
    contexto += "[Fonte: " + resultado["nome_arquivo"] + ", página " + str(resultado["pagina"]) + "]\n"
    contexto += resultado["texto"] + "\n\n"

regras = (
    "Você é um assistente que responde dúvidas sobre editais.\n"
    "Regras:\n"
    "1. Responda usando somente as informações dos trechos abaixo.\n"
    "2. No final da resposta, cite a fonte entre colchetes, com o nome do edital e a página. Exemplo: [Edital_X.pdf, página 3].\n"
    "3. Se a resposta não estiver nos trechos, diga apenas: Não encontrei essa informação nos documentos.\n"
    "4. Responda em português, de forma curta e direta."
)

prompt = regras + "\n\nTrechos:\n" + contexto + "\nPergunta: " + pergunta

cliente_gemini = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
resposta = cliente_gemini.models.generate_content(model="gemini-3.8-flash", contents=prompt)

print(resposta.text)
