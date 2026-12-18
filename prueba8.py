#-------------------------
# 1. Cargar un pdf
#-------------------------

from langchain_community.document_loaders import PyPDFLoader

# Ruta del archivo PDF (debe estar en la misma carpeta o usa la ruta completa)
ruta_pdf = "ins_pacientes.pdf"

# Cargar el PDF
loader = PyPDFLoader(ruta_pdf)
documentos = loader.load()

# Mostrar cuántas páginas tiene y un fragmento
#print(f"Se cargaron {len(documentos)} páginas.")
#print("\nPrimer página:")
#print(documentos[0].page_content[:22])  # Muestra los primeros 500 caracteres de la primera página

#-----------------------------------------------------
# 2. Dividir texto en trozos manejables (chunks) 
#-----------------------------------------------------
#Esto es importante porque:
# - Los modelos tienen límites de contexto (por ejemplo, 16k tokens en GPT-4o-mini).
# - No puedes enviar un PDF de 50 páginas de golpe.
# - Dividir en "chunks" te permite buscar y generar respuestas usando solo la información relevante.
#
# Uso de RecursiveCharacterTextSplitter en LangChain
# Este splitter divide el texto en trozos de tamaño definido, intentando no cortar palabras y
# manteniendo coherencia semántica.

from langchain.text_splitter import RecursiveCharacterTextSplitter

# Configuramos el splitter
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,      # Tamaño máximo del chunk en caracteres
                         # Cada fragmento tendrá como máximo unos 500 caracteres (100-150 palabras)

    chunk_overlap=50,    # Solapamiento entre chunks (para mantener contexto)
    length_function=len, # Función para medir longitud (en caracteres)
    separators=["\n\n", "\n", " ", ""]  # Prioridad de separadores para hacer el corte
)

# Suponiendo que ya tienes 'todos_los_documentos' cargados desde antes
chunks = text_splitter.split_documents(documentos)  # chunks es una lista con todos los fragmentos del PDF.

# Mostrar el nombre del archivo cargado
for doc in documentos:
    print(f"Archivo cargado: {doc.metadata['source']}")

# Mostrar cuántos chunks se crearon
print(f"\nSe crearon {len(chunks)} chunks")

#-----------------------------------------------------
# 2.1 Ver el contenido de cada chunk del archivo 
#-----------------------------------------------------
#Esto es util porque:
# - Para asegurarte de que el texto no esté cortado de forma extraña.
# - Para ajustar chunk_size u otros parámetros del splitter.
# - Para depurar errores antes de crear embeddings o usar RAG.
#
#print(chunks)
#
for i, chunk in enumerate(chunks):
    print(f"\nChunk {i + 1} (Archivo: {chunk.metadata['source']})")
    print("-" * 60)
    print(chunk.page_content)
    print("-" * 60)




