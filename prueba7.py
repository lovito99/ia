# 0. Instalaciones:
# pip install pypdf         # Permite leer y manipular archivos PDF
#
# pip install langchain_community   # Contiene herramientas, cargadores y componentes 
#                             (ej: PyPDFLoader, Chroma, etc.)
#
# Se puede instalar ambos:
# pip install pypdf langchain_community
#
#----------------------------------------
# 1. Cargar un pdf
#----------------------------------------

from langchain_community.document_loaders import PyPDFLoader

# Ruta del archivo PDF (debe estar en la misma carpeta o usa la ruta completa)
ruta_pdf = "ins_pacientes.pdf"

# Cargar el PDF
loader = PyPDFLoader(ruta_pdf)
documentos = loader.load()

# Mostrar cuántas páginas tiene y un fragmento
print(f"\nSe cargaron {len(documentos)} páginas.")
print("\nPrimera página:")
print(documentos[0].page_content[:37])  # Muestra los primeros 500 caracteres de la primera página
