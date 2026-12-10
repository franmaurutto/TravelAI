"""
Regenera el vectorstore (Chroma) a partir de los documentos de la carpeta rag/.

Hay que correrlo cada vez que se agregan o modifican documentos en rag/:

    python indexar.py

Hace lo mismo que las celdas de indexación del notebook TravelAI.ipynb:
carga los .md, los divide en chunks, calcula los embeddings con Gemini
y los guarda en vectorstore/. Los envía en lotes con una pausa entre
ellos para no superar la cuota gratuita de la API de Gemini.

Importante: cerrar app.py antes de correrlo.
"""

import time

from langchain_chroma import Chroma
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import RAG_PATH, VECTORSTORE_PATH
from src.embeddings import gemini_embeddings


TAMANIO_LOTE = 90
PAUSA_SEGUNDOS = 65


def cargar_documentos():

    loader = DirectoryLoader(
        str(RAG_PATH),
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    )

    return loader.load()


def dividir_en_chunks(documentos):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    return text_splitter.split_documents(documentos)


def indexar():

    print("1. Cargando documentos de rag/ ...")
    documentos = cargar_documentos()
    print(f"   Documentos cargados: {len(documentos)}")

    for documento in documentos:
        print(f"   - {documento.metadata['source']}")

    print("\n2. Dividiendo en chunks...")
    chunks = dividir_en_chunks(documentos)
    print(f"   Chunks generados: {len(chunks)}")

    print("\n3. Borrando el índice anterior...")
    vectorstore = Chroma(
        persist_directory=str(VECTORSTORE_PATH),
        embedding_function=gemini_embeddings
    )
    vectorstore.delete_collection()

    vectorstore = Chroma(
        persist_directory=str(VECTORSTORE_PATH),
        embedding_function=gemini_embeddings
    )

    print("\n4. Calculando embeddings y guardando en Chroma...")

    for inicio in range(0, len(chunks), TAMANIO_LOTE):

        lote = chunks[inicio:inicio + TAMANIO_LOTE]
        vectorstore.add_documents(documents=lote)

        guardados = min(inicio + TAMANIO_LOTE, len(chunks))
        print(f"   Guardados {guardados} de {len(chunks)} chunks")

        if guardados < len(chunks):
            print(f"   Esperando {PAUSA_SEGUNDOS} segundos por la cuota gratuita de Gemini...")
            time.sleep(PAUSA_SEGUNDOS)

    print("\nListo. Chunks almacenados:", vectorstore._collection.count())


if __name__ == "__main__":

    indexar()
