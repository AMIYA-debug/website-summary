import os
from dotenv import load_dotenv
from langchain_community.document_loaders import WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings,ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

OPENROUTER_API_KEY=os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    raise RuntimeError("OPENROUTER_API_KEY is not set")

os.environ["OPENAI_API_KEY"]=OPENROUTER_API_KEY
os.environ["OPENAI_BASE_URL"]="https://openrouter.ai/api/v1"

embeddings=OpenAIEmbeddings(model="text-embedding-3-small")
llm=ChatOpenAI(model="nvidia/nemotron-3-nano-30b-a3b:free")

prompt=ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are given raw webpage article text. Generate a concise, well-structured summary highlighting the main ideas and key points. Do not describe page structure, navigation, or metadata."
        ),
        ("user","{input}")
    ]
)

passer=StrOutputParser()
chain=prompt|llm|passer


def get_web_content(url):
    loader=WebBaseLoader(
        web_paths=[url],
        header_template={
            "User-Agent":"Mozilla/5.0 (X11; Linux x86_64)"
        }
    )
    docs=loader.load()
    return docs[0].page_content


def make_chunk_docs(doc):
    text_splitter=RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=200
    )
    chunks=text_splitter.create_documents([doc])
    return chunks


def vector_db(chunks):
    db=Chroma.from_documents(chunks,embedding=embeddings)
    return db


def query_output(db):
    docs=db.similarity_search("main content summary",k=5)
    combined="\n\n".join(d.page_content for d in docs)
    response=chain.invoke({"input":combined})
    return response
