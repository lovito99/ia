from langchain_text_splitters import RecursiveCharacterTextSplitter


def recursivo(texto: str, tamano: int = 500, solapamiento: int = 50) -> list[str]:
    divisor = RecursiveCharacterTextSplitter(
        chunk_size=tamano,
        chunk_overlap=solapamiento,
        length_function=len,
        separators=["\n\n## ", "\n\n", "\n", " ", ""],
    )
    return divisor.split_text(texto)
