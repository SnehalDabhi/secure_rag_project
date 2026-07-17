import chromadb
from chromadb.utils import embedding_functions

# -------------------------------------------------------------
# FUNCTIONALITY: Initialize database and setup storage location
# -------------------------------------------------------------
# This creates a folder on your computer named "secure_vector_db"
# where our secured data will live permanently.
chroma_client = chromadb.PersistentClient(path="./secure_vector_db")

# -------------------------------------------------------------
# FUNCTIONALITY: Load the local translation (embedding) model
# -------------------------------------------------------------
# We are using "all-MiniLM-L6-v2". It runs locally on your machine 
# and translates English text chunks into mathematical vectors.
embedding_model = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

# -------------------------------------------------------------
# FUNCTIONALITY: Create our secure "filing cabinet" (Collection)
# -------------------------------------------------------------
collection = chroma_client.get_or_create_collection(
    name="enterprise_docs", 
    embedding_function=embedding_model
)

# -------------------------------------------------------------
# FUNCTIONALITY: Define our Mock Enterprise Data
# -------------------------------------------------------------
# Notice we have mixed data: some is basic tech stuff, some is sensitive HR data,
# and some is top-secret executive acquisition strategy.
documents = [
    # Engineering Data
    "The main production database uses a PostgreSQL cluster deployed on AWS Aurora.",
    "The API gateway routing configuration is managed via the /src/gateway/routes.json file.",
    
    # HR Data
    "Standard employee health benefits include 100% dental coverage and a 401k match up to 4%.",
    "Performance review templates must be submitted via the Workday portal by Q3.",
    
    # Executive Data (Strict L3 Access)
    "CONFIDENTIAL: The proposed acquisition strategy for TargetCorp involves a 40% cash offer.",
    "Executive salary tiers for Level 7 Partners start at a base of $250,000 annually."
]

# Unique identifiers for each document chunk
ids = [f"doc_{i}" for i in range(len(documents))]

# -------------------------------------------------------------
# FUNCTIONALITY: Apply Access Control Tags (Metadata)
# -------------------------------------------------------------
# We map a security clearance and department to every single document.
# Clearance levels: 1 = All staff, 2 = Managers/HR, 3 = Executives only.
metadata_tags = [
    {"department": "ENG", "clearance_level": 1}, # PostgreSQL info
    {"department": "ENG", "clearance_level": 1}, # API Gateway info
    {"department": "HR",  "clearance_level": 2}, # Benefits info
    {"department": "HR",  "clearance_level": 2}, # Review info
    {"department": "EXEC", "clearance_level": 3}, # Acquisition info
    {"department": "EXEC", "clearance_level": 3}  # Executive Salaries
]

# -------------------------------------------------------------
# FUNCTIONALITY: Store everything in the Vector Database
# -------------------------------------------------------------
print("🔒 Seeding secure enterprise vector store...")
collection.add(
    documents=documents,
    metadatas=metadata_tags,
    ids=ids
)
print("✅ Ingestion complete! Database secured and populated.")