# Aegis CRM - AI-First HCP Interaction Logging & Chat Assistant

Aegis CRM is an advanced, AI-first pharmaceutical CRM system built for medical sales representatives. It features a side-by-side design: a structured **HCP Interaction Form** on the left, and a conversational **AI Chatbot Assistant** on the right. 

Following regulatory and usability guidelines, **representatives do not need to fill out the form manually**. They speak or type interactions to the AI assistant, which parses details, extracts entities, and populates the form in real-time.

---

## 🚀 Key Features & UX Implementations

*   **AI Form Synchronization**: Real-time entities (HCP names, visit dates, products, samples, action items, sentiment, materials shared, and outcomes) are synced to form inputs as soon as the assistant extracts them.
*   **Isolate Edit Preview (Human-in-the-Loop)**: Live side-by-side diff previews highlight changes. Revising specific fields (e.g. changing names or sentiment) only modifies those inputs, keeping all other fields unchanged.
*   **Hands-free Voice Messaging**: Integrated **Speech-to-Text** (Web Speech API) inside the chatbot input field, complete with dynamic pulsating microphone animations.
*   **Sticky Chat Panel Layout**: Pinned layout constraints force only the left form panel to scroll vertically, keeping the AI Assistant fixed in the viewport at all times.
*   **Highly Visible Scrollbars**: Scrollbar tracks and thumbs are styled with high-contrast clinical teal indicators for accessibility.
*   **No-Login Bypassing**: The CRM boots directly into the interaction console.

---

## 🛠️ Technical Stack

*   **Frontend**: React (TypeScript), Redux Toolkit (state management), RTK Query (API caching), Vanilla CSS.
*   **Backend**: Python, FastAPI, SQLAlchemy (async SQLite database connection).
*   **AI Agent Framework**: LangGraph (supervisor routing and state transitions).
*   **LLMs**: Groq Cloud APIs powered by **`openai/gpt-oss-20b`** (supervisor router) and **`openai/gpt-oss-120b`** (response generation and tool tasks).
*   **Database**: SQLite local file (`crm.db`).

---

## 🤖 Integrated Agent Tools (10 Tools)

The LangGraph supervisor routes user prompts to ten specific sales-oriented tools:

| Tool | Action | Example Prompt |
| :--- | :--- | :--- |
| **`log_interaction`** | Extracts entities and saves a new meeting to the DB | *"Met with Dr. Smith today to discuss Lipitor, gave 5 samples."* |
| **`edit_interaction`** | Modifies existing interactions with live form diff previews | *"Change the sentiment to negative and the doctor to Dr. John."* |
| **`add_hcp`** | Creates and registers a new doctor profile in the system | *"Add a new doctor named Dr. Alan Turing, Cardiologist."* |
| **`search_interaction`** | Searches past meeting logs via NLP | *"Find all interactions where Keytruda was discussed."* |
| **`hcp_lookup`** | Displays physician specialty, location, and past timeline | *"Show profile details for Dr. Rao."* |
| **`followup_recommendation`** | Formulates clinical strategic roadmaps based on engagement history | *"What should I focus on for my next visit with Dr. Rao?"* |
| **`schedule_followup`** | Saves follow-up appointments to Interaction History | *"Schedule a follow-up with Dr. Rao on August 5th at 3pm."* |
| **`product_lookup`** | Queries drug indications, dosage instructions, and stock | *"Tell me about Lipitor."* |
| **`compliance_audit`** | Audits sample distribution logs against FDA limits (max 20) | *"Run a compliance check on Dr. Rao."* |
| **`sales_summary`** | Generates representative weekly performance summaries | *"Generate my weekly sales summary."* |

---

## 📦 Getting Started

### 1. Database Initialization
Seed the SQLite database with products and doctor profiles (Dr. Rao, Dr. Sharma, Dr. Patil, Dr. Smith, Dr. John):
```bash
# In the backend directory
python -m app.seed
```

### 2. Run the Backend Server
Start the FastAPI server on port 8000:
```bash
# In the backend directory
python -m uvicorn app.main:app --reload
```

### 3. Run the Frontend Dev Server
Start the Vite React development server on port 5173 (configured with reverse proxy mapping `/api` requests to port 8000):
```bash
# In the frontend directory
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## 🧪 Testing the Conversational Sync Flow

1.  **Log a Visit**: In the chatbot input, send:
    > *"Today I met with Dr. Smith and discussed product X efficiency. The sentiment was positive, and I shared the brochures."*
    *   *Result*: The form dropdown will auto-select **Dr. Smith**, set the sentiment to **Positive**, add **Brochures.** to the list, and write the topics.
2.  **Request Edit**: Send:
    > *"Sorry, the name is not Smith, it is John and the sentiment is negative."*
    *   *Result*: The form dropdown updates to **Dr. John** and the sentiment switches to **Negative** in real-time, displaying a comparison check in the chat bubble.
3.  **Confirm**: Click **Confirm Save** or type *"Yes, confirm"* ➡️ The change commits successfully with no dropdown reversions.
