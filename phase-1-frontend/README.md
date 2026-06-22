# Phase 1 — Frontend SPA (Complaint Intake Form)

This folder contains the Single Page Application (SPA) frontend for the Rasoi Rasta Voice of the Customer (VoC) analyzer.

---

## 🛠️ Tech Stack
* **HTML5:** Semantic workspace layout.
* **Tailwind CSS v3 (CDN):** Modern styling, dark mode theme.
* **Alpine.js v3 (CDN):** Lightweight reactive state machine.
* **Fetch API (Vanilla JS):** Core web client.

---

## 🚀 How to Run Locally

1. Open a terminal or file manager and navigate to this directory.
2. Open [index.html](file:///e:/antigravity%20projects/RAG%20Pipline%20for%20PM/RAG-Pipeline-for-Product-managers/phase-1-frontend/index.html) in any modern web browser (Double-click or drag-and-drop into a browser window).
3. **No local server or build tools are required.**

---

## 💡 How to Test the Interface

1. **Persona Toggle:** Use the "🍽️ Diner Platform" vs "🏪 Merchant POS" switcher on the left. The theme accents, background glow, and categories list will update dynamically without page reloads.
2. **Demo Guide Quick-Test Cases:**
   * To speed up evaluation, click on the test-case cards in the left sidebar (e.g. "Razorpay Failure" or "KOT Delay Glitch").
   * The app will auto-populate the form with PII context and realistic complaint descriptions.
3. **Offline Pipeline Simulation:**
   * By default, the SPA attempts to POST form data to the local n8n instance at `http://localhost:5678/webhook/rasoi-voc`.
   * If n8n is not yet running (which is configured in Phase 2), the SPA will display a warning in the console and **gracefully fall back to an offline RAG simulation model**.
   * This allows you to inspect the loading states, visual skeleton screens, responsive badges, and reconciled metadata outputs without needing active backend infrastructure.
