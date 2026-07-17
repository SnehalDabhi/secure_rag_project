# 🔒 Deterministic RAG Segmentation Framework

## 🚀 Overview

I designed this framework to solve a major security challenge in enterprise AI: internal data exposure and cross-tenant leakage. When a company deploys Retrieval-Augmented Generation (RAG), the LLM queries a shared vector database to fetch context.

Without strict access controls at the retrieval layer, a standard employee could ask the model a sensitive question—such as *"What are the salary tiers for senior management?"*—and the system would fetch restricted HR documents because they are mathematically similar to the query, leaking confidential data to unauthorized users.

My goal with this project was to build a middleware security layer that enforces strict logical boundaries directly on the vector database, making sure sensitive documents never even reach the LLM candidate pool.

---

## 🏗️ How the Security Boundary Works

Instead of relying on the LLM to "ignore" restricted files, the security constraint is handled mathematically at the database layer before the LLM is ever called.

```text
  [User Query + JWT Session Token]
                 │
                 ▼
    ┌──────────────────────────┐
    │  Python Security Layer   │ ──► Intercepts query & injects metadata filter
    └──────────────────────────┘
                 │ (Rewritten Query)
                 ▼
    ┌──────────────────────────┐
    │     Vector Database      │ ──► Performs isolated semantic search
    │   (ChromaDB/Pinecone)    │     (Ignores unauthorized indices)
    └──────────────────────────┘
                 │ (Secure Context Only)
                 ▼
           [ LLM Engine ]

```

---

## 🛠️ What I Built

The framework implements a two-stage defense-in-depth approach to guarantee secure data isolation:

### 1. Document Metadata Ingestion

During the ingestion and chunking phase, every text document embedded into the vector database (ChromaDB/Pinecone) is stamped with immutable metadata attributes detailing its target department and access control permissions.

```python
# Example of an ingestion payload containing security attributes
vector_metadata = {
    "source": "Q4_Financial_Review.pdf",
    "department": "Finance",
    "clearance_level": "L3"
}

```

### 2. Deterministic Query Rewriting (Middleware)

When a user submits a prompt, my backend middleware interceptor verifies their identity claims (simulated via session tokens). Before querying the database, the middleware dynamically rewrites the vector database search parameters to inject a strict metadata constraint.

* If a user with **L1 clearance** queries the database, the query is rewritten to append a mandatory filter:
`filter={"clearance_level": "L1"}`

---

## 📊 The Results

* **Deterministic Isolation:** Because the database filters by metadata before calculating vector similarity, unauthorized files are mathematically ignored. The LLM never "sees" the data, completely neutralizing cross-tenant leakage.
* **Neutralizing Indirect Prompt Injection:** If a malicious document containing injection attacks is saved in an L3 folder, it cannot be retrieved by an L1 user, effectively stopping the spread of unauthorized exploits.
* **Minimal Latency Overhead:** Enforcing deterministic filtering at the vector database level avoids expensive, high-latency post-processing checks on the LLM side.
