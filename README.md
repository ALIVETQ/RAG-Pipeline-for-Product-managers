Rasoi Rasta: VoC Intake & Roadmap Pipeline
This project automates the Voice of Customer (VoC) pipeline for Rasoi Rasta, transforming raw customer feedback into actionable roadmap insights using n8n and Google Gemini.

Overview
The pipeline automatically categorizes customer feedback, checks for relevance against existing Product Requirement Documents (PRDs), and provides immediate acknowledgment to the customer.

How it works:
Ingestion: Feedback is received via Webhook.

Storage: Data is logged into Google Sheets for tracking.

Analysis: The AI Agent compares the feedback against the current PRDs stored in Pinecone Vector Store.

Routing: Feedback is tagged as a "Product Issue" or "Roadmap Gap" using Gemini.

Engagement: An automated, personalized email is sent to the customer acknowledging their input.

Tech Stack
Workflow Automation: n8n

LLM/AI Engine: Google Gemini (via AI Agent)

Vector Database: Pinecone

Data Storage: Google Sheets

Communication: Gmail API

 Workflow Diagram
 Setup Instructions
Clone the repository.

Configure n8n: Import the provided .json workflow file into your n8n instance.

Environment Variables: Ensure you have your credentials configured for:

Google Sheets API

Pinecone API Key

Google Gemini API Key

Gmail OAuth2 Credentials

Vector Store: Ensure your Pinecone index is populated with your current PRD documents.

Webhook: Update the Webhook URL in your frontend or feedback intake form to point to your deployed n8n instance.

Roadmap Integration
Critical Gaps: Feedback flagged as a "Critical Gap" is prioritized for review.

PRD Alignment: The system automatically references matched_prd_items to see if a feature request is already planned.
