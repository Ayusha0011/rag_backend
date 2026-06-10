# RAG Backend — Findings Report

## 1. Chunking Strategy Comparison

### Test Setup
- Document: postgres.pdf
- Embedding model: gemini-embedding-001 (3072 dimensions)
- Query: "Write facts from this document"
- Vector DB: Qdrant with Cosine similarity

### Results

A comparison was performed using the same document processed through two different chunking strategies to determine which approach would improve retrieval performance. When semantic chunking was applied, the entire document was treated as a single text segment, resulting in one chunk with a confidence score of 0.508. When recursive chunking was performed, the document was divided into six smaller chunks. Under this approach, the highest-scoring chunk achieved a confidence score of 0.5435, and three relevant chunks were retrieved from different sections of the document.

Although the numerical difference between the confidence scores was relatively small, a noticeable difference was observed in the quality of the retrieved results. Semantic chunking consistently returned the entire document as a single result, whereas recursive chunking returned more focused and context-specific passages. For this short document, better retrieval results were achieved with smaller chunks, as specific relevant sections could be returned instead of the complete document.


### Observations

**Semantic chunking** produced only 1 chunk for this document. The entire
document was treated as a single topic, which makes sense given that postgres.pdf
is a focused document about a single subject. The retrieval score was 0.508 but
the returned chunk contained the full document text, which is not ideal for
precise retrieval. For short, single-topic documents, semantic chunking tends
to under-split.

**Recursive chunking** produced 6 chunks at 500 characters each with 50
character overlap. This gave more granular results — the top scoring chunk
(0.5435) contained the most relevant paragraph about PostgreSQL's versatility,
and three distinct chunks were returned covering different aspects of the
document. The overlap between chunks (50 chars) helped avoid losing context
at boundaries.

**Recursive Chunking** performed better on this document because it
produced meaningful granular chunks that matched specific parts of the query.
Semantic chunking is better suited for longer, multi-topic documents where
topic boundaries are more distinct.

**Agent response quality** was consistent across both methods. Both the
semantic session (user101) and recursive session (user202) returned accurate,
well-formed answers about PostgreSQL importance. The agent correctly grounded
its responses in retrieved content without hallucinating.

### Memory Layer Observation
The memory test with session user102 revealed a minor issue — when asked to
summarize a previous statement without prior history in the session, the agent
defaulted to explaining its own instructions rather than summarizing content.
This is expected behavior since Redis had no prior messages for that session.
When tested with the correct session flow (same session_id across turns),
memory worked correctly and the agent referenced previous responses.

---

## 2. Similarity Search Algorithm Comparison

### Test Setup
- Two Qdrant collections: documents (Cosine), documents_dot (Dot Product)
- Same vectors copied to both collections for fair comparison
- Three test queries about PostgreSQL

### Results
Three test questions were run through both search methods to evaluate their relative performance. The first question, "What is PostgreSQL?", was processed using both approaches, and an identical answer was returned with a confidence score of 77%. The second question, "Who created PostgreSQL?", was then evaluated, and both methods again produced the same result, this time with a confidence score of 79%. Finally, a query regarding the benefits of PostgreSQL was submitted, and both methods returned matching answers with the highest observed confidence score of 80%.

Throughout the evaluation, complete agreement was observed between the two search methods, as no differences were found in the selection of the most relevant answer. In a few instances, response times of approximately four seconds were recorded. However, this delay was not caused by the search process itself. Rather, additional time was required for the AI model to convert the query into vector representations before retrieval could be performed. Once this preprocessing step was completed, the actual database search was consistently performed in less than one second.


### Observations

Both algorithms returned identical scores across all three queries.
## 3. Embedding Model

- Model: gemini-embedding-001
- Output dimensions: 3072
- Retrieval scores observed: 0.50 – 0.81 depending on query specificity
- Strengths: strong semantic understanding, handles technical content well,
  unit-normalized output simplifies similarity calculations
- Limitations: free tier capped at 100 requests/minute, requires rate limiting
  logic for large documents, adds latency to both upload and search operations

---

## 4. Overall Recommendations

For production deployment of this system:

- Use recursive chunking for large documents and speed-critical pipelines.
  Use semantic chunking for multi-topic documents where precision matters more
  than speed.
- Use cosine similarity as the default Qdrant distance metric. It is robust
  across different embedding models and normalization states.
- Cache query embeddings where repeated queries are expected to reduce Gemini
  API calls and avoid rate limiting.
- Use session_id management carefully with Redis — ensure clients always pass
  the same session_id across turns for memory to function correctly.