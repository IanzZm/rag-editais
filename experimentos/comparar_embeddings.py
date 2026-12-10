from sentence_transformers import SentenceTransformer

model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
frases = [
    "Quando é a matrícula do reingresso?",
    "Qual a data para se matricular?",
    "Qual o valor da bolsa?",
]

vetores = model.encode(frases)
print(vetores.shape)

similaridades = model.similarity(vetores, vetores)
print(similaridades)
