# Sabi AI Architecture

**Version:** 1.0  
**Status:** Active  
**Project:** Sabi AI  
**Repository:** Sabi_AI  
**Architecture Style:** Modular, Production-Grade Retrieval-Augmented Generation (RAG)

---

# Vision

Sabi AI is a production-grade Retrieval-Augmented Generation (RAG) platform designed to preserve, retrieve, and reason over Nigerian and African cultural knowledge.

Rather than functioning as a generic chatbot, Sabi AI is engineered as a long-term cultural intelligence platform capable of indexing historical books, ethnographic studies, oral traditions, archival records, newspapers, academic literature, and multilingual knowledge while maintaining explainability and source attribution.

The primary goals are:

- Preserve African cultural knowledge.
- Build trustworthy AI grounded in verifiable sources.
- Enable explainable retrieval.
- Support multilingual knowledge retrieval.
- Provide long-term scalable infrastructure.

---

# Engineering Philosophy

Sabi AI is built around six engineering principles.

## 1. Preserve Structure

Document structure is never discarded.

```
Document
    └── Section
            └── Paragraph
                    └── Chunk
```

Every processing stage enriches the hierarchy instead of flattening it.

---

## 2. Metadata is First-Class

Metadata is considered part of retrieval.

Examples include:

- document id
- section id
- chunk id
- page numbers
- note references
- bibliography references
- language
- publication year
- source
- document type

---

## 3. Explainable Retrieval

Every generated answer must be traceable.

```
Answer

↓

Chunk

↓

Paragraph(s)

↓

Section

↓

Document

↓

Source
```

---

## 4. Modular Design

Every component has one responsibility.

Modules should be independently replaceable.

---

## 5. Deterministic Processing

The indexing pipeline should produce consistent results from identical input.

No stage should introduce unnecessary randomness.

---

## 6. Architecture Before Implementation

Major engineering decisions are documented before implementation.

Architecture is governed through ADRs (Architecture Decision Records).

---

# High-Level System Architecture

```
                    RAW KNOWLEDGE

                          │
                          ▼

                Knowledge Ingestion Engine

                          │
                          ▼

             Knowledge Representation Engine

                          │
                          ▼

                  Embedding Engine

                          │
                          ▼

                  Retrieval Engine

                          │
                          ▼

                     GraphRAG

                          │
                          ▼

                 Reranking Engine

                          │
                          ▼

                 Answer Generation

                          │
                          ▼

                   Evaluation Engine
```

---

# Complete Processing Pipeline

```
Raw Documents

(PDF, DOCX, TXT, HTML, Books)

                │
                ▼

Document Extraction

                │
                ▼

Cleaning & Normalization

                │
                ▼

Knowledge Archive (JSONL)

                │
                ▼

Document Loader

                │
                ▼

Section Parser

                │
                ▼

Paragraph Splitter

                │
                ▼

Semantic Chunker

                │
                ▼

Metadata Builder

                │
                ▼

Validator

                │
                ▼

Embedding Generation

                │
                ▼

Vector Database

                │
                ▼

Hybrid Retrieval

(Dense + BM25)

                │
                ▼

GraphRAG

                │
                ▼

Cross-Encoder Reranker

                │
                ▼

LLM

                │
                ▼

Grounded Answer
```

---

# Project Structure

```
Sabi_AI/

├── extractors/
├── processors/
├── chunkers/
├── embeddings/
├── retrievers/
├── graph/
├── evaluation/
├── scripts/
├── tests/
├── docs/
└── data/ (ignored from Git)
```

---

# Tier 1 — Knowledge Ingestion Engine

Purpose:

Transform raw documents into a clean, structured knowledge archive.

Current Pipeline

```
Raw Documents

↓

Text Extraction

↓

Cleaning

↓

Normalization

↓

Footnote Processing

↓

Reference Processing

↓

Structured JSONL Archive
```

Responsibilities

- Extract text
- Remove OCR noise
- Preserve document hierarchy
- Preserve note markers
- Preserve bibliography
- Normalize formatting
- Export structured JSONL

Output

```
Clean JSONL Documents
```

Status

✅ Complete

---

# Tier 2 — Knowledge Representation Engine

Purpose

Convert JSONL documents into retrieval-ready semantic objects.

Pipeline

```
Document

↓

Section

↓

Paragraph

↓

Chunk
```

Modules

```
models.py

section_parser.py

paragraph_splitter.py

semantic_chunker.py

metadata_builder.py

validator.py
```

Domain Models

```
Document

↓

Section

↓

Paragraph

↓

Chunk
```

Status

🚧 In Progress

---

# Tier 3 — Embedding Engine

Purpose

Generate dense semantic vector representations.

Canonical Model

```
BAAI/bge-m3
```

Responsibilities

- Batch embeddings
- Embedding cache
- Vector generation
- Token counting

Output

```
Vector Database
```

Status

⏳ Planned

---

# Tier 4 — Retrieval Engine

Purpose

Retrieve relevant knowledge efficiently.

Architecture

```
Dense Retrieval

+

BM25 Retrieval

↓

Hybrid Retrieval
```

Responsibilities

- Dense retrieval
- Lexical retrieval
- Hybrid search
- Candidate generation

Status

⏳ Planned

---

# Tier 5 — GraphRAG Engine

Purpose

Expand retrieval using knowledge relationships.

Graph Models

```
KnowledgeNode

KnowledgeEdge
```

Responsibilities

- Entity relationships
- Context expansion
- Graph traversal
- Multi-hop reasoning

Graph remains an independent bounded context.

Status

⏳ Planned

---

# Tier 6 — Reranking Engine

Purpose

Improve retrieval quality by reordering retrieved candidates before they reach the LLM.

Pipeline

```
Hybrid Retrieval

↓

Top-K Candidates

↓

Cross-Encoder

↓

Relevance Scores

↓

Best Chunks
```

Responsibilities

- Cross-Encoder reranking
- Candidate scoring
- Context selection
- Final ranking

Status

⏳ Planned

---

# Tier 7 — Answer Generation

Purpose

Generate grounded responses using retrieved evidence.

Pipeline

```
Question

↓

Retrieved Chunks

↓

LLM

↓

Grounded Answer

↓

Citations
```

Requirements

- No hallucinated citations
- Source attribution
- Explainable reasoning
- Context-aware generation

Status

⏳ Planned

---

# Tier 8 — Evaluation & Benchmarking

Purpose

Measure system quality objectively.

Metrics

- Precision@K
- Recall@K
- MRR
- NDCG
- Hit Rate
- Context Precision
- Faithfulness
- Answer Relevance
- Latency
- Throughput

Status

⏳ Planned

---

# Domain Model Hierarchy

```
Document
│
├── metadata
├── notes
├── references
└── sections
        │
        ├── paragraphs
        └── chunks
```

---

# Embedding Strategy

Canonical embedding model:

```
BAAI/bge-m3
```

Used for

- Semantic chunking
- Dense retrieval
- Vector indexing

Using multiple embedding models is discouraged unless supported by benchmark evaluations.

---

# Retrieval Strategy

```
Dense Search

+

BM25

↓

Hybrid Retrieval

↓

GraphRAG

↓

Cross-Encoder Reranking

↓

LLM
```

---

# Dependency Direction

```
Extractors

↓

Processors

↓

Chunkers

↓

Embeddings

↓

Retrievers

↓

Graph

↓

Evaluation
```

Dependencies must only flow downward.

---

# Engineering Standards

All production code should follow these standards.

- Python dataclasses
- slots=True
- Type hints
- Comprehensive docstrings
- Small focused modules
- Single Responsibility Principle
- Composition over inheritance
- Deterministic processing
- Unit-testable components

---

# Accepted Architecture Decisions

| ADR | Decision | Status |
|------|----------|--------|
| ADR-001 | Preserve document hierarchy | ✅ |
| ADR-002 | Metadata is first-class | ✅ |
| ADR-003 | Hybrid Retrieval (Dense + BM25) | ✅ |
| ADR-004 | Graph is a separate bounded context | ✅ |
| ADR-005 | Document.content is required | ✅ |
| ADR-006 | Paragraph is a first-class domain model | ✅ |
| ADR-007 | Paragraph-based semantic chunking | ✅ |
| ADR-008 | Canonical embedding model: BAAI/bge-m3 | ✅ |
| ADR-009 | One embedding model across the retrieval pipeline | ✅ |

---

# Architectural Constraints

The following rules must not be violated without an approved ADR.

- Preserve document hierarchy.
- Preserve explainable retrieval.
- Metadata must remain first-class.
- Graph must remain independent.
- Do not replace BAAI/bge-m3 without benchmarking.
- Do not merge unrelated module responsibilities.
- Every processing stage enriches existing domain objects.
- Every public component should be independently testable.
- Keep the pipeline deterministic.

---

# Long-Term Roadmap

```
Tier 1  ✅ Knowledge Ingestion

Tier 2  🚧 Knowledge Representation

Tier 3  ⏳ Embedding Engine

Tier 4  ⏳ Retrieval Engine

Tier 5  ⏳ GraphRAG Engine

Tier 6  ⏳ Reranking Engine

Tier 7  ⏳ Answer Generation

Tier 8  ⏳ Evaluation & Benchmarking
```

---

# Guiding Principle

> **Sabi AI is engineered as long-term infrastructure rather than a prototype.**

Every engineering decision should prioritize:

- correctness
- explainability
- modularity
- maintainability
- scalability
- reproducibility

over short-term implementation convenience.