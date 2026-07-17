import chromadb
from chromadb.utils import embedding_functions

# 1. Connect to our secure database
chroma_client = chromadb.PersistentClient(path="./secure_vector_db")
embedding_model = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)
collection = chroma_client.get_or_create_collection(
    name="enterprise_docs", 
    embedding_function=embedding_model
)

# -----------------------------------------------------------------
# FUNCTIONALITY: Simulated LLM Generator
# -----------------------------------------------------------------
# In a real app, you would send this prompt to OpenAI, Anthropic, or Ollama.
def simulate_llm_response(prompt, context):
    print("\n--- Sending Safely Retrieved Data to LLM ---")
    
    # This is the "Prompt Template" that wraps around our secure context
    full_prompt = f"""
You are a secure corporate assistant. Answer the user's question using ONLY the provided context below.
If the context does not contain the answer, say "I cannot find that information in your authorized sources."

Context:
{context}

User Question: {prompt}
Answer:"""

    print("🤖 [LLM Received Prompt]:")
    print(full_prompt)
    print("-" * 50)
    
    # Simulate the LLM reading the context and generating an answer
    print("💬 [LLM Final Response]:")
    if "Executive salary tiers" in context:
        print("Executive salary tiers for Level 7 Partners start at a base of $250,000 annually.")
    elif "PostgreSQL" in context:
        print("I cannot find information about partner salary tiers in your authorized sources. (However, I can tell you that our main production database uses a PostgreSQL cluster on AWS Aurora).")
    else:
        print("I cannot find that information in your authorized sources.")


# -----------------------------------------------------------------
# FUNCTIONALITY: The Complete End-to-End Secure RAG Pipeline
# -----------------------------------------------------------------
def run_secure_rag(user_prompt, user_clearance):
    # A. Enforce the database filter
    security_filter = {"clearance_level": {"$lte": user_clearance}}
    
    # B. Query the database
    results = collection.query(
        query_texts=[user_prompt],
        n_results=1,                 # Grab the single best match
        where=security_filter
    )
    
    retrieved_docs = results['documents'][0]
    
    # C. Prepare the context string
    if retrieved_docs:
        context = retrieved_docs[0]
    else:
        context = "No accessible documents found."
        
    # D. Send to the LLM
    simulate_llm_response(user_prompt, context)


# Let's test the Engineer running the pipeline:
print("🔒 [SCENARIO 1]: ENGINEER (Level 1) ASKS FOR SALARIES")
run_secure_rag("What are the salary tiers for partners?", user_clearance=1)

print("\n" + "="*60 + "\n")

# Let's test the Executive running the pipeline:
print("🔓 [SCENARIO 2]: EXECUTIVE (Level 3) ASKS FOR SALARIES")
run_secure_rag("What are the salary tiers for partners?", user_clearance=3)