# Google Sheet Ledger Template

**Project:** Rasoi Rasta VoC Analyzer
**Component:** Track 1 - Secure PII Logging

In accordance with our dual-lane architecture, all Personally Identifiable Information (PII) is stripped from the main RAG pipeline and sent to a secure Google Sheet acting as our Customer Support CRM / Ledger.

## Column Mapping

When configuring the Google Sheets node in n8n, map the incoming webhook payload to the following exact column headers (Row 1):

| Column | Header Name | Data Type / Description | Example |
| :--- | :--- | :--- | :--- |
| **A** | `Ticket_ID` | Auto-generated UUID or row timestamp | `REQ-8192A` |
| **B** | `Timestamp` | ISO 8601 Date/Time of submission | `2026-06-18T14:30:00Z` |
| **C** | `Persona` | The product line the complaint originates from | `merchant` or `diner` |
| **D** | `Customer_Name` | Secure PII: Full name of the submitter | `Tanishq Sharma` |
| **E** | `Customer_Email` | Secure PII: Email address of the submitter | `tanishq@example.com` |
| **F** | `Restaurant_Name` | Applicable for Merchants only (Null for Diners) | `Rasoi Bistro Delhi` |
| **G** | `Severity` | User-defined urgency level | `critical`, `high`, `medium`, `low` |
| **H** | `Category` | High-level issue classification | `KOT Sync Failure` |

## Security Notes
- This sheet must be restricted via Google Workspace IAM to only the Support and Product Lead teams.
- The `Ticket_ID` generated in Column A will be passed down "Track 2" (The RAG Pipeline) as `source_context.ticket_row_id`. This allows the PM to look up the user's email in this secure sheet *only if* they decide to follow up on the product gap, keeping the AI sandbox completely devoid of real user emails.
