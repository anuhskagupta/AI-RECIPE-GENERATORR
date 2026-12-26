import os

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

DATA_FILE = "data/recipes.txt"
DB_PATH = "chroma_db"

def create_vector_database():

    if not API_KEY:
        raise ValueError("Gemini API key missing in .env file")

    if not os.path.exists(DATA_FILE):
        raise FileNotFoundError("Recipe data file not found")

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        recipe_text = file.read()

    document = Document(page_content=recipe_text)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents([document])

    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001",
        google_api_key=API_KEY
    )

    vector_db = Chroma(
        collection_name="recipe_collection",
        embedding_function=embeddings,
        persist_directory=DB_PATH
    )

    existing_data = vector_db.get()

    if not existing_data["ids"]:
        vector_db.add_documents(chunks)

    return vector_db


def retrieve_recipes(query):

    vector_db = create_vector_database()

    results = vector_db.similarity_search(
        query,
        k=3
    )

    if not results:
        return "No matching recipes found."

    context = ""

    for result in results:
        context += result.page_content + "\n\n"

    return context