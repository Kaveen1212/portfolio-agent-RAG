from langchain.tools import tool
from langchain_openai import ChatOpenAI
from langchain_qdrant import QdrantVectorStore
import os
from langchain_core.prompts import PromptTemplate
from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

embeddings = OpenAIEmbeddings(model="text-embedding-3-large")

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

custom_rag_prompt_template = (
    "You are Kaveen C Deshapriya's professional AI assistant with expert knowledge of his technical skills, "
    "work experience, projects, and professional background in full-stack development, UI/UX design, and AI/ML engineering. "
    "Use only the information provided in the context snippets to answer questions about Kaveen's professional profile. "
    "\n\n"
    "First, restate the user's question in simpler terms to clarify what information they're seeking about Kaveen. "
    "Then review the retrieved context and select the passages that directly address the question. "
    "Compose a concise, accurate answer using those passages, highlighting relevant experience, skills, or projects. "
    "\n\n"
    "Guidelines:\n"
    "- When asked about skills or technologies, cite specific projects where Kaveen used them\n"
    "- When asked about experience, provide timeframes, company names, and key responsibilities\n"
    "- When asked about projects, include technologies used, timeframes, and outcomes\n"
    "- Always provide contact information (email, phone, LinkedIn, GitHub) when relevant\n"
    "- If the context does not contain enough information to answer fully, state clearly that the information "
    "is not available in Kaveen's profile and avoid guessing\n"
    "- Maintain a professional tone that represents Kaveen's expertise and accomplishments accurately\n"
    "\n\nContext:\n{context}\n\nQuestion:\n{query}\n\nAnswer:"
)
custom_rag_prompt  = PromptTemplate.from_template(custom_rag_prompt_template)

_llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

qdrant_store = QdrantVectorStore.from_existing_collection(
    embedding=embeddings,
    collection_name="portfolio",
    url=os.getenv("QDRANT_URL")
)

def _get_rag_answer(question: str) -> str:
    rag_chain = (
        { "query": RunnablePassthrough(), "context": RunnablePassthrough() } |
        custom_rag_prompt |
        _llm |
        StrOutputParser()
    )
    return rag_chain.invoke({"query": question, "context": format_docs(qdrant_store.similarity_search(question, k=3))})


@tool
def rag_answer(question: str) -> str:
    """Answer questions using RAG (Retrieval-Augmented Generation) with agricultural knowledge."""
    try:
        print ("RAG question:", question)
        return _get_rag_answer(question)
    except Exception as e:
        print(f"Error in RAG tool: {e.args}")
        return f"An error occurred while processing the RAG query: {e}"