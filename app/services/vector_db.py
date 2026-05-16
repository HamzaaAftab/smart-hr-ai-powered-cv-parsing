import os
from pinecone import Pinecone, ServerlessSpec
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

# 1. Pinecone Client Setup
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
pc = Pinecone(api_key=PINECONE_API_KEY)

INDEX_NAME = "smart-hr-cvs"
# Hum NVIDIA ka naya 'nv-embed-v1' use karenge jiski dimension 4096 hoti hai.
# (Note: Agar kal ko OpenAI use karna ho jese text-embedding-3-small, tou ye 1536 hogi)
DIMENSION = 4096 

def get_pinecone_index():
    """
    Check karta hai agar index exist karta hai tou wohi return kare, 
    warna naya cloud index create kar de.
    """
    # Pinecone ke existing indexes ki list nikal rahe hain
    existing_indexes = [index_info["name"] for index_info in pc.list_indexes()]
    
    if INDEX_NAME not in existing_indexes:
        print(f"Creating new Pinecone index: {INDEX_NAME}...")
        pc.create_index(
            name=INDEX_NAME,
            dimension=DIMENSION,
            metric="cosine", # Cosine similarity text matching ke liye best hoti hai (angle between vectors)
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1" # Free tier aksar yahan banta hai
            )
        )
    return pc.Index(INDEX_NAME)

# Index ko globally initialize kar rahe hain taake baar baar connect na karna pare
index = get_pinecone_index()


# 2. NVIDIA Embedding Client Setup
# Hum OpenAI ka hi async client use kar rahe hain, magar URL aur Key NVIDIA ki de rahe hain
embedding_client = AsyncOpenAI(
    api_key=os.getenv("NVIDIA_API_KEY"),
    base_url="https://integrate.api.nvidia.com/v1"
)

async def generate_embedding(text: str) -> list[float]:
    """
    Is function ka kaam hai kisi bhi English/Urdu text ko le kar
    usay numbers ke array (vectors) mein convert karna.
    """
    try:
        response = await embedding_client.embeddings.create(
            input=[text],
            model="nvidia/nv-embed-v1", # NVIDIA ka latest 'nv-embed-v1' model
            encoding_format="float",
            extra_body={"input_type": "passage"} # NVIDIA API ki requirement hoti hai passage batana
        )
        # Vector numbers ki list yahan se return hogi (length 4096)
        return response.data[0].embedding
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return []

async def upsert_cv_to_pinecone(cv_id: str, cv_text: str, metadata: dict):
    """
    HR jab CV upload karega tou hum is function ko bulayenge.
    Ye CV ke text ko numbers mein badal kar Pinecone mein store karega.
    """
    vector = await generate_embedding(cv_text)
    
    if vector:
        # Pinecone hamesha is format mein data leta hai: (ID, VECTOR, METADATA)
        # ID: CV ki unique pehchan (Firebase doc ID ho sakti hai)
        # VECTOR: Wo 1024 numbers
        # METADATA: Extra info jese Candidate ka naam, taake jab search ho tou naam bhi pata chale
        index.upsert(vectors=[(cv_id, vector, metadata)])
        return True
    return False

async def search_matching_cvs(jd_text: str, top_k: int = 5):
    """
    Jab HR koi Job Description search karega, tou hum isko bulayenge.
    Ye function Top K (e.g., 5) best matching CVs nikal kar layega.
    """
    # Step A: JD ko numbers mein convert karo
    query_vector = await generate_embedding(jd_text)
    
    if query_vector:
        # Step B: Pinecone se kaho ke is JD ke numbers se milte julte CV vectors nikal do
        results = index.query(
            vector=query_vector,
            top_k=top_k,
            include_metadata=True # Important: Taake Pinecone sirf ID nahi, candidate ka data (metadata) bhi return kare
        )
        return results
    return None
