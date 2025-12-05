from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_qdrant import QdrantVectorStore
from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader("F:/portfolio/backend/data/docs/document.pdf")
pages = loader.load_and_split()

load_dotenv()

qdrant_url = os.getenv("QDRANT_URL")

embeddings = OpenAIEmbeddings(model="text-embedding-3-large")

splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

chunks = splitter.split_documents(pages)

data = loader.load()

documents = splitter.split_documents(data)


qdrant = QdrantVectorStore.from_documents(
    chunks,
    embedding=embeddings,
    url=qdrant_url,
    prefer_grpc=False,
    collection_name="portfolio",
)

print("Qdrant index loaded successfully.")