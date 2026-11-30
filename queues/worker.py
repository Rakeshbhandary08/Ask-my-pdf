from dotenv import load_dotenv
from openai import Client
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore
import os


load_dotenv()

#client
client=Client(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

#Vector embedding
embedding_model=GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

vector_db=QdrantVectorStore.from_existing_collection(url="http://localhost:6333",
                                           collection_name="sypnosis_genai",
                                           embedding=embedding_model)

def process_query(query:str):

    print('Searching Chunks',query)

    search_results=vector_db.similarity_search(query=query)

    context="\n\n\n".join([
    f"Page Content: {r.page_content}\nPage Number: {r.metadata['page_label']}\nFile Location: {r.metadata['source']}"
    for r in search_results])

    SYSTEM_PROMPT = f"""You are a helpful assistant that answers questions using ONLY the context below.

    If the answer is not in the context, say you don't know.
    Always mention the page number where the answer came from.

    Context: {context} """

    response=client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role":"system","content":SYSTEM_PROMPT},
            {"role":"user","content":query}
        ]
    )

    print(f"🤖: {response.choices[0].message.content}")
    return response.choices[0].message.content

    