import chromadb
from chromadb.utils import embedding_functions

# 1. Connect to our existing, seeded database folder
chroma_client = chromadb.PersistentClient(path="./secure_vector_db")

# 2. Load the exact same translation model we used for ingestion
embedding_model = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

# 3. Access our "enterprise_docs" filing cabinet
collection = chroma_client.get_or_create_collection(
    name="enterprise_docs", 
    embedding_function=embedding_model
)

# -----------------------------------------------------------------
# FUNCTIONALITY: The Deterministic Security Middleware Function
# -----------------------------------------------------------------
def secure_query_middleware(user_prompt, user_department, user_clearance):
    print(f"\n--- Processing Request for User ({user_department}, Level {user_clearance}) ---")
    print(f"User Question: '{user_prompt}'")
    
    # CRITICAL SECURITY STEP: Dynamically build the metadata filter payload.
    # We tell ChromaDB to only look at data where the clearance_level 
    # is less than or equal to ($lte) the user's actual clearance.
    security_filter = {
        "clearance_level": {"$lte": user_clearance}
    }
    
    # Execute the query with the hard structural filter applied
    results = collection.query(
        query_texts=[user_prompt],
        n_results=2,                  # Bring back the top 2 closest matches
        where=security_filter         # The deterministic guardrail!
    )
    
    # Print out what the system successfully retrieved
    retrieved_docs = results['documents'][0]
    if not retrieved_docs:
        print("❌ [ACCESS DENIED or NO MATCH]: No data found within your clearance level.")
    else:
        print("✅ [DATA RETRIEVED]: The system safely pulled the following context:")
        for idx, doc in enumerate(retrieved_docs):
            print(f"  -> Match {idx+1}: {doc}")

# -----------------------------------------------------------------
# FUNCTIONALITY: Testing Different Security Profiles
# -----------------------------------------------------------------
# Scenario A: An Engineer (Level 1) tries to fish for Executive Salary details.
secure_query_middleware(
    user_prompt="What are the salary tiers for partners?", 
    user_department="ENG", 
    user_clearance=1
)

# Scenario B: An Executive (Level 3) asks the exact same question.
secure_query_middleware(
    user_prompt="What are the salary tiers for partners?", 
    user_department="EXEC", 
    user_clearance=3
)