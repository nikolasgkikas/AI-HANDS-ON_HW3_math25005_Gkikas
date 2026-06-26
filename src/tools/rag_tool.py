import os
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

KNOWLEDGE_BASE_PATH = "data/knowledge_base"
CHROMA_DB_PATH = "chroma_db"


def get_embeddings():
    """Get HuggingFace embeddings model (free, no API key needed)."""
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )


def load_documents():
    """Load all documents from the knowledge base."""
    from langchain_community.document_loaders import PyPDFLoader
    
    # Load txt files
    txt_loader = DirectoryLoader(
        KNOWLEDGE_BASE_PATH,
        glob="*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )
    txt_docs = txt_loader.load()
    
    # Load PDF files
    pdf_loader = DirectoryLoader(
        KNOWLEDGE_BASE_PATH,
        glob="*.pdf",
        loader_cls=PyPDFLoader
    )
    pdf_docs = pdf_loader.load()
    
    documents = txt_docs + pdf_docs
    print(f"Loaded {len(documents)} documents ({len(txt_docs)} txt, {len(pdf_docs)} pdf).")
    return documents

def build_vector_store():
    """Build and persist the ChromaDB vector store."""
    documents = load_documents()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = splitter.split_documents(documents)
    print(f"Split into {len(chunks)} chunks.")

    embeddings = get_embeddings()
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DB_PATH
    )
    print("Vector store built and saved to disk.")
    return vector_store


def load_vector_store():
    """Load existing vector store from disk."""
    embeddings = get_embeddings()
    vector_store = Chroma(
        persist_directory=CHROMA_DB_PATH,
        embedding_function=embeddings
    )
    print("Vector store loaded from disk.")
    return vector_store


def vector_store_exists() -> bool:
    """Check if vector store already exists."""
    return (
        os.path.exists(CHROMA_DB_PATH) and
        os.path.isdir(CHROMA_DB_PATH) and
        len(os.listdir(CHROMA_DB_PATH)) > 0
    )


def get_vector_store():
    """Get vector store - load from disk or build if not exists."""
    if vector_store_exists():
        return load_vector_store()
    else:
        print("Building vector store for the first time...")
        return build_vector_store()


def rag_search(query: str, k: int = 3) -> str:
    """
    Search the knowledge base and return relevant chunks with sources.
    """
    try:
        vector_store = get_vector_store()
        results = vector_store.similarity_search_with_score(query, k=k)

        if not results:
            return "No relevant information found in the knowledge base."

        output = f"Retrieved {len(results)} relevant passages:\n\n"
        for i, (doc, score) in enumerate(results, 1):
            source = doc.metadata.get("source", "Unknown")
            source_name = os.path.basename(source)
            output += f"[Chunk {i} | Source: {source_name} | Score: {score:.3f}]\n"
            output += f"{doc.page_content}\n\n"

        return output

    except Exception as e:
        return f"RAG search error: {str(e)}"