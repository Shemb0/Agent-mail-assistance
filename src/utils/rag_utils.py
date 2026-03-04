from langchain_community.document_loaders import TextLoader
from langchain_text_splitters  import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.tools import create_retriever_tool
from dotenv import load_dotenv


load_dotenv()

loader = TextLoader('src/data/email.txt')
documens = loader.load()
text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    chunk_size=100, chunk_overlap=50)

docs_split = text_splitter.split_documents(documens) 

vector_store = Chroma.from_documents(
    documents=docs_split,embedding=OpenAIEmbeddings(),persist_directory="./chroma_db")

retriver = vector_store.as_retriever(search_kwargs={"k": 3})

retriver_tool = create_retriever_tool(
    retriever=retriver,
    name="retrieve_products_and_services",
    description="search and return information about products or services")

def get_retriever_tool():
    return retriver_tool