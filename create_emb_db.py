from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
import os
from dotenv import load_dotenv

load_dotenv()

with open('10_klas_edited.md', 'r', encoding='utf-8') as f:
    full_text = f.read()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1500,      
    chunk_overlap=200,    
    
    separators=[
        "\n§",            
        "\nВправи для повторення",  
        "\n\n",           
        "\n1.",         
        "\n2.",           
        ".\n1)",          
        "\n"             

    ],
    
    length_function=len,
    is_separator_regex=False
)

chunks = splitter.split_text(full_text)

embeddings = OpenAIEmbeddings(
    api_key=os.getenv("OPENAI_API_KEY"),
    model="text-embedding-3-small" 
)

vectorstore = Chroma.from_texts(
    texts=chunks,
    embedding=embeddings,
    persist_directory="./db"
)