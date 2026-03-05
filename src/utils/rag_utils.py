from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_core.tools import Tool
from dotenv import load_dotenv

load_dotenv()

loader = TextLoader('src/data/email.txt')
documents = loader.load()

text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    chunk_size=100,
    chunk_overlap=50
)

docs_split = text_splitter.split_documents(documents)

vector_store = Chroma.from_documents(
    documents=docs_split,
    embedding=OpenAIEmbeddings(),
    persist_directory="./chroma_db"
)

retriever = vector_store.as_retriever(search_kwargs={"k": 3})

def run_retriever(query: str) -> str:
    docs = retriever.invoke(query)
    return "\n\n".join([d.page_content for d in docs])

retriever_tool = Tool(
    name="retrieve_products_and_services",
    description="search and return information about products or services",
    func=run_retriever
)

def get_retriever_tool():
    return retriever_tool