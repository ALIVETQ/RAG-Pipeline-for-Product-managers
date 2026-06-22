# Pinecone Setup Guide

**Project:** Rasoi Rasta VoC Analyzer
**Component:** Vector Database configuration for RAG matching.

This document outlines the required configuration for setting up our free-tier Pinecone index, which will store embeddings of our PRD documents. We will use these embeddings to match incoming customer complaints with active product roadmap items.

## 1. Index Configuration

For compatibility with Gemini text embeddings (`text-embedding-004`), the index must be created with the following specs:

- **Index Name:** `rasoi-voc-index`
- **Dimensions:** `768` (Standard output dimension for Gemini text-embedding-004)
- **Metric:** `cosine` (Recommended for semantic text matching)
- **Pod Type/Environment:** Free tier Serverless (e.g., `aws` / `us-east-1` depending on region availability)

## 2. Namespace Strategy

To ensure relevant context retrieval and prevent a "Diner" complaint from matching against a "POS" internal architecture PRD, we will use strict namespacing.

- **Namespace 1:** `merchant-pos`
  - Contains PRDs related to kitchen tickets, inventory, staff, and hardware.
- **Namespace 2:** `diner-app`
  - Contains PRDs related to bookings, promotions, payments, and customer UI.

*During the n8n workflow, the RAG tool must dynamically select the namespace based on the `persona` field submitted in the frontend form.*

## 3. Metadata Schema

When upserting PRD chunks into Pinecone, the following metadata schema MUST be attached to each vector to allow Gemini to formulate proper gap-analysis answers.

```json
{
  "prd_title": "string (e.g., 'Real-time Live Inventory Synchronization')",
  "section": "string (e.g., '4. Known Edge Cases & Mitigations')",
  "status": "string (e.g., 'Active Development', 'Scoping', 'Completed')",
  "persona": "string (e.g., 'merchant' or 'diner')",
  "text_chunk": "string (The actual raw text content of this chunk for Gemini to read)"
}
```

## 4. Upserting Workflow (Future Phase)
1. Read `.md` PRD files.
2. Chunk text by Markdown headings (`##`).
3. Pass chunks to Google Gemini `text-embedding-004` API to get a 768-dimensional float array.
4. Push to Pinecone URL using the respective namespace and metadata schema.
