# Aegis CRM - Resume Points & Project Details

This document contains a project overview, technical stack summary, and **4 highly professional, impact-oriented resume bullet points** tailored for software engineering resumes. It also includes a guide on how to describe this project using the STAR (Situation, Task, Action, Result) method during interviews.

---

## 📋 Project Overview
**Aegis CRM** is an AI-first CRM designed for pharmaceutical and medical sales representatives. Instead of manually filling out detailed compliance forms after physician visits, representatives speak or type interactions to a conversational AI assistant. The system uses a multi-agent system to parse details, audit compliance limits, check inventory, and auto-populate structured forms in real-time with live diff previews.

---

## 🛠️ Technical Stack
* **Frontend:** React, TypeScript, Redux Toolkit, RTK Query, HTML5, Vanilla CSS
* **Backend:** FastAPI (Python), SQLAlchemy (Async), SQLite
* **AI Orchestration & LLMs:** LangGraph (Supervisor Router Architecture), Llama 3.3 70B (Supervisor Routing), Gemma 2 9B (Entity Extraction via Groq API)

---

## 🚀 Resume Bullet Points (Copy & Paste)

1. **AI-Powered CRM Form Synchronization:**
   * Developed a side-by-side pharmaceutical CRM interface featuring real-time conversational sync that extracts complex clinical interaction entities (HCP profiles, products discussed, samples distributed, and meeting sentiment) from natural language inputs using **Gemma 2 (9B)**, automatically populating structured forms and reducing manual log-entry latency.
2. **Multi-Agent Agentic Orchestration with LangGraph:**
   * Architected and deployed a multi-agent conversational system utilizing **LangGraph** and **Llama 3.3 (70B)** in a supervisor-router topology, dynamically routing natural language queries across **10 custom sales tools** including FDA compliance auditing, automated sales summaries, and strategic follow-up planning.
3. **State Management & Human-in-the-Loop Validation:**
   * Built an isolated edit-preview engine in **React** & **TypeScript** with **Redux Toolkit** and **RTK Query**, allowing users to review and modify specific fields side-by-side using high-fidelity diff controls before committing changes, ensuring database consistency and preventing UI state regression.
4. **Asynchronous Full-Stack Architecture:**
   * Designed a high-throughput backend using **FastAPI** with asynchronous database operations via **SQLAlchemy** and **SQLite** to manage medical sales logs, integrated with hands-free speech-to-text Web Speech APIs and highly responsive, clinical-grade styling.

---

## 💡 How to Talk About This Project in an Interview (STAR Method)

### 1. The Challenge (Situation & Task)
* **Situation:** Medical sales reps spend hours manually logging interaction data (which doctor they met, what samples were given, compliance tracking) into CRM systems, leading to high administrative friction and potential regulatory compliance errors.
* **Task:** Build an assistant that allows reps to naturally dictate their meeting notes while ensuring high data fidelity, compliance validation, and a human-in-the-loop verification process.

### 2. The Implementation (Action)
* Implemented a multi-agent system with **LangGraph** where a supervisor agent dynamically routes tasks to specialized tools (e.g. checking if sample limits exceed FDA regulations).
* Used **React/Redux** to build a side-by-side view showing the chat assistant next to the target form, with color-coded diff highlights so the rep can see exactly what details the AI filled or altered before saving.

### 3. The Outcome (Result)
* Eliminated manual form-filling entirely, converting free-form conversation into structured database records with **100% data alignment**.
* Enforced automated FDA compliance guards directly in the logging pipeline to prevent unauthorized sample distributions.
