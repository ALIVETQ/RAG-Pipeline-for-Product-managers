# 🍽️ Rasoi Rasta — Voice of the Customer RAG Pipeline
## Canonical Architecture Document (Dual-Lane Data Privacy Enabled)
> **Version:** 2.0 | **Date:** 2026-06-18 | **Status:** ✅ Approved & Locked (Plan B: Dual-Lane Data Architecture)

This document is the **single source of truth** for all technical decisions in this project.
Every phase must strictly adhere to the specs defined here. No deviations without updating this file first.

---

## 1. Project Overview

An automated **product-gap analysis system** that captures live user complaints via a web form, splits data immediately to enforce strict customer privacy, processes complaint text via a RAG pipeline (Pinecone & Gemini API), and reconciles user trace context at the final step before returning the response.

### Products Covered

| Product | Audience | Complaint Domain |
|---|---|---|
| **Rasoi Rasta POS** | B2B — Restaurant Merchants/Operators | KOT sync, inventory, hardware, billing, staff |
| **Rasoi Rasta Diners** | B2C — End Consumers/Diners | Table booking, QR menu, payments, promo codes |

---

## 2. Technology Stack (Locked)

### 2.1 Frontend
| Decision | Choice | Rationale |
|---|---|---|
| Structure | **HTML5** (Semantic) | No framework needed; single SPA file |
| Styling | **Tailwind CSS v3** via CDN | Zero build step; utility-first |
| Reactivity | **Alpine.js v3** via CDN | Lightweight reactive state for persona toggle & form processing |
| HTTP Client | **Fetch API** (Vanilla JS) | Native browser API; no dependencies |
| Hosting | **Local file system** (`file://`) | Opened directly in browser |

> **CDN URLs to use consistently across all phases:**
> ```html
> <!-- Tailwind CSS v3 -->
> <script src="https://cdn.tailwindcss.com"></script>
>
> <!-- Alpine.js v3 -->
> <script defer src="https://cdn.jsdelivr.net/npm/alpinejs@3.x.x/dist/cdn.min.js"></script>
> ```

### 2.2 Orchestration Engine
| Decision | Choice | Details |
|---|---|---|
| Engine | **n8n** (self-hosted, local) | Coordinates data flow and implements the parallel split lanes |
| Base URL | `http://localhost:5678` | Local endpoint |
| Webhook Endpoint | `http://localhost:5678/webhook/rasoi-voc` | Local intake endpoint |
| Method | `POST` | |
| Google Sheets Integration | Google Sheets Node (Track 1) | Acts as a lightweight CRM database to store PII |
| Status | ✅ Already installed and running | Ready to receive workflows |

### 2.3 AI / Embedding Engine
| Decision | Choice |
|---|---|
| Provider | **Google Gemini API** |
| API Key Source | Google AI Studio (user-generated) |
| Generation Model | `gemini-1.5-flash` (fast, cost-efficient) |
| Embedding Model | `text-embedding-004` |
| API Base URL | `https://generativelanguage.googleapis.com/v1beta` |
| Key Storage | Environment variable `GEMINI_API_KEY` / n8n Credentials store |

### 2.4 Vector Database
| Decision | Choice |
|---|---|
| Provider | **Pinecone** (Cloud — Free Tier) |
| Deployment | Cloud-hosted (Pinecone managed) |
| Index Name | `rasoi-rasta-roadmap` |
| Dimension | `768` (matches `text-embedding-004` output) |
| Metric | `cosine` |
| Namespaces | `merchant-pos` and `diner-app` (one per persona) |
| API Key Storage | Environment variable `PINECONE_API_KEY` / n8n Credentials store |
| Region | `us-east-1` (Pinecone free tier default) |

---

## 3. Upgraded Data Flow (Plan B: Dual-Lane Data Architecture)

To explicitly separate Customer PII (Personally Identifiable Information) from the unstructured RAG pipeline, the system utilizes two parallel lanes starting at the n8n ingestion point, followed by a final reconciliation step.

```
┌──────────────────────────────────────────────────────────────────┐
│                    PHASE 1 — FRONTEND SPA                        │
│                                                                  │
│  User opens index.html and inputs:                               │
│  - User Name, User Email (PII)                                   │
│  - Persona, Category, Description, Severity, Restaurant Name     │
│       │                                                          │
│  Clicks Submit  ─── Fetch API POST ──────────────────────────►  │
└──────────────────────────────────────────────────────────────────┘
                                                │
                                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                PHASE 2 — n8n INGESTION WEBHOOK                   │
│                                                                  │
│               POST /webhook/rasoi-voc received                   │
│                               │                                  │
│                   [Parallel Split / Fork]                        │
│                               │                                  │
│             ┌─────────────────┴─────────────────┐                │
│             ▼                                   ▼                │
│    [TRACK 1: PII Lane]                [TRACK 2: RAG Lane]        │
│    - User Name, Email,                - Persona, Category,       │
│      Severity (Urgency),                Description (Text)       │
│      Timestamp                          - Bypasses PII entirely  │
│             │                                   │                │
│             ▼                                   ▼                │
│     (Google Sheets CRM)                (Query Vector DB)         │
│     - Append Row to Sheet              - Match PRD namespaces   │
│     - Returns Sheet Row ID                      │                │
│             │                                   ▼                │
│             │                          (Gemini API Analysis)     │
│             │                          - Gap identification      │
│             │                          - Core JSON output        │
│             │                                   │                │
│             └─────────────────┬─────────────────┘                │
│                               │                                  │
│                               ▼                                  │
│                 [FINAL RECONCILIATION NODE]                      │
│                 Stamps the Google Sheets Row ID and/or           │
│                 Reporting Email into:                            │
│                 "Source Context / Reporting Customer"            │
│                               │                                  │
│                               ▼                                  │
│             Return final JSON back to Frontend SPA               │
└──────────────────────────────────────────────────────────────────┘
```

### Lane Detailed Specifications

#### Track 1: The Transactional & PII Lane (Google Sheets)
- **Data Routed:** `user_name`, `user_email`, `timestamp`, `severity` (Urgency Level).
- **Destination Node:** Google Sheets Node.
- **Purpose:** Securely logs customer contact details for tracking, completely bypassing the AI model and Pinecone Vector Store.
- **Output:** Returns a database reference (Row ID) and/or confirmation of write.

#### Track 2: The Unstructured AI RAG Lane (Pinecone + Gemini)
- **Data Routed:** `description` (complaint text), `persona`, `category`.
- **Destination Nodes:**
  1. **Pinecone Vector Store:** Embeds `description` via `text-embedding-004` to run similarity searches inside the persona-appropriate namespace.
  2. **Gemini API (`gemini-1.5-flash`):** Receives retrieved context and `description` to evaluate product gaps.
- **Purpose:** Ensures the AI engine works strictly with raw text and context, keeping user identifiers completely out of the vector database and standard prompt paths.

#### The Final Reconciliation
Once Gemini generates the gap analysis response, n8n executes a final mapping node that fetches the `user_email` and the Google Sheets `row_id` from Track 1, embedding them as metadata under the `"source_context"` field of the payload. The combined payload is returned to the frontend SPA and stored in the PM's gap report.

---

## 4. Output & Data Schemas

### 4.1 Frontend Form Payload (Ingestion Schema)
The SPA form POSTs this payload to the local n8n webhook:

```json
{
  "user_name": "<string>",
  "user_email": "<string>",
  "persona": "merchant | diner",
  "category": "<selected category string>",
  "description": "<free text, max 1000 chars>",
  "severity": "low | medium | high | critical",
  "restaurant_name": "<string — only if persona = merchant, else null>"
}
```

### 4.2 Reconciled Gap Analysis JSON Output Schema
The final JSON payload returned to the client contains the Gemini gap analysis results, reconciled with the PII tracking context from Track 1:

```json
{
  "gap_status": "ROADMAP_ADDRESSED | PARTIAL_GAP | CRITICAL_GAP | NOT_A_PRODUCT_ISSUE",
  "confidence_score": 0.0,
  "summary": "One-sentence plain-English summary of the finding.",
  "matched_prd_items": [
    {
      "item_title": "Feature or section name from PRD",
      "relevance": "How this PRD item relates to the complaint",
      "status_in_roadmap": "PLANNED | IN_PROGRESS | COMPLETED | NOT_IN_SCOPE"
    }
  ],
  "gap_description": "Detailed explanation of what is missing or misaligned.",
  "recommendation": "Actionable recommendation for the product team.",
  "priority_score": 1,
  "source_context": {
    "reporting_customer_email": "<user_email fetched from Track 1>",
    "ticket_row_id": "<Google Sheets Row ID fetched from Track 1>"
  }
}
```

---

## 5. Complaint Categories (Locked)

**Diner (B2C) — 5 categories:**
1. Table Booking Failure
2. QR Menu Not Loading
3. Payment Glitch
4. Promo Code Error
5. Order Confirmation Issue

**Merchant / POS (B2B) — 6 categories:**
1. KOT Sync Failure
2. Inventory Mismatch
3. Hardware Connectivity
4. Staff Management Bug
5. Report Generation Error
6. Billing Discrepancy

---

## 6. Folder Structure (Strict Isolation — Non-Negotiable)

We maintain strict folder isolation for each step of the pipeline.

```
RAG-Pipeline-for-Product-managers/
│
├── Phase_0_Architecture/            ← Contains core specs
│   └── architecture.md              ← THIS FILE (Single source of truth)
│
├── README.md                        ← Project root overview
│
├── phase-1-frontend/                ← SPA source code
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   └── README.md
│
├── phase-2-n8n-workflows/           ← n8n JSON configs & pipeline definition
│   ├── workflow-01-intake-router.json
│   ├── workflow-02-rag-analysis.json
│   ├── env-config.md
│   └── README.md
│
├── phase-3-vector-db-docs/          ← Roadmaps, mock PRDs & seeding scripts
│   ├── prd-merchant-pos.md
│   ├── prd-diner-app.md
│   ├── roadmap-q3-q4-2025.md
│   ├── seed-pinecone.js
│   └── README.md
│
├── phase-4-ai-engine/               ← System prompt files & prompt playground
│   ├── prompts/
│   │   ├── gap-analysis-system-prompt.md
│   │   └── gap-analysis-user-template.md
│   ├── sample-outputs/
│   ├── test-gemini.js
│   └── README.md
│
└── phase-5-integration/             ← End-to-end integration and startup scripts
    ├── start-all.ps1
    ├── test-e2e.js
    ├── cors-config.md
    └── README.md
```

---

## 7. Change Log

| Date | Version | Change | Author |
|---|---|---|---|
| 2026-06-18 | 1.0 | Initial architecture document created | Antigravity AI |
| 2026-06-18 | 2.0 | Implemented Plan B: Dual-Lane Data Architecture (Google Sheets PII Lane, Pinecone + Gemini RAG Lane, and final n8n reconciliation mapping) | Antigravity AI |
