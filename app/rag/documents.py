import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings

chroma_client = chromadb.PersistentClient("./chroma_db")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def add_documents(tenant_id:int,file_path:str):
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(documents)
    collections = chroma_client.get_or_create_collection(f"tenant_{tenant_id}")
    for i,chunk in enumerate(chunks):
        collections.add(
            documents=[chunk.page_content],
            ids=[f"doc_{tenant_id}_{i}"]
        )

def search_documents(tenant_id:int,question:str):
    collections =  chroma_client.get_or_create_collection(f"tenant_{tenant_id}")
    results = collections.query(
        query_texts=[question],
        n_results=3
    )
    return results["documents"][0]