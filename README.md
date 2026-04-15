# 🚀 ResumeForge Pro - AI Resume Tailoring Web Platform

![ResumeForge Banner](https://img.shields.io/badge/Platform-Web-blue)
![React](https://img.shields.io/badge/React-19-61dafb?logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi)
![Google Gemini](https://img.shields.io/badge/AI-Gemini%202.0%20Flash-orange?logo=google)

**ResumeForge Pro** (formerly Resume-TailorExtension-Pro) is a next-generation platform designed to dynamically tailor resumes against specific job descriptions using LLMs. It generates an ATS-optimized, beautifully styled PDF or DOCX file instantly.

Originally built as a Chrome Extension, the platform has evolved into a fully-fledged premium **Web Application** featuring a Glassmorphism aesthetic, stateful profile management, and a seamless dual-pane tailoring workflow.

---

## 🎯 Architecture & Tech Stack

This repository is structured as a **Monorepo** consisting of a React Vite frontend and a Python FastAPI backend.

### **Frontend** (`/web-frontend`)
A modern, dark-themed, glassmorphic Single Page Application.
*   **Core:** React 19, TypeScript, Vite
*   **Routing & State:** React Router DOM, Zustand (localStorage persistence)
*   **Styling:** Tailwind CSS v3, Framer Motion (animations), Lucide React (icons)
*   **Data Handling:** React Hook Form, Zod, Axios

### **Backend** (`/backend`)
A high-performance asynchronous API for orchestrating AI generation and PDF compilation.
*   **Framework:** FastAPI, Uvicorn
*   **AI Engine:** Google Gemini 2.0 Flash (`google-genai` client)
*   **PDF/DOCX Generation:** WeasyPrint (HTML to PDF), Jinja2 (Templating), `python-docx`
*   **Validation:** Pydantic (Strong type-safety mirroring frontend TypeScript interfaces)

---

## 🌊 Project Flow & Workflow

Here is how the application runs end-to-end:

### 1. Profile Generation (`/`)
The user lands on the **Dashboard (`Dashboard.tsx`)**. Here, they fill out their Master Resume profile—containing Personal Info, Education, Experience, Skills, and Projects. 
*   **Flow:** The data is pushed to the `Zustand` store, which automatically synchronizes and persists it in the browser's `localStorage`.

### 2. Tailoring Execution (`/tailor`)
The user navigates to the **Tailor Resume (`Tailor.tsx`)** tab and pastes the desired **Job Description**.
*   **Flow:** When the user hits "Tailor", an API request with the master profile and the job description is sent to the backend (`POST /api/tailor`).

### 3. AI Processing (Backend)
*   FastAPI receives the Pydantic-validated payload.
*   It feeds the Job Description and the current Resume into **Google Gemini 2.0 Flash**.
*   The AI evaluates the ATS (Applicant Tracking System) compatibility, extracts missing/matched keywords, and rewrites the bullet points *without fabricating experience* (truth-preserving).
*   The API returns a `TailorResponse` combining the new `Resume` JSON, the ATS Score, and actionable suggestions.

### 4. Results & Export
*   The React frontend gracefully animates the results onto the screen (ATS circular score, keyword tags).
*   The user reviews the modifications and clicks **"Download PDF"**.
*   The frontend calls `POST /api/generate-pdf` with the newly tailored JSON. The backend passes the JSON into a **Jinja2 Professional Resume Template** and uses **WeasyPrint** to render a beautiful, ATS-readable PDF format, returning it to the browser as a binary blob.

---

## 📂 Code Structure Overview

```text
📦 ResumeForge-Pro
 ┣ 📂 backend
 ┃ ┣ 📂 src
 ┃ ┃ ┣ 📂 app
 ┃ ┃ ┃ ┣ 📂 api/         # FastAPI Route definitions (tailor.py, documents.py)
 ┃ ┃ ┃ ┣ 📜 main.py      # FastAPI entry point & CORS configuration
 ┃ ┃ ┃ ┗ 📜 config.py    # Environment variables settings
 ┃ ┃ ┣ 📂 models         # Pydantic schemas (resume.py)
 ┃ ┃ ┣ 📂 prompts        # LLM instruction files
 ┃ ┃ ┗ 📂 services       # Gemini & WeasyPrint orchestration logic
 ┃ ┣ 📂 templates        # Jinja HTML templates for the final Resume layout
 ┃ ┗ 📜 requirements.txt 
 ┃
 ┗ 📂 web-frontend
   ┣ 📂 src
   ┃ ┣ 📂 lib            # api.ts (Axios wrapper), store.ts (Zustand state)
   ┃ ┣ 📂 pages          
   ┃ ┃ ┣ 📜 Dashboard.tsx # Form for building the base Resume profile
   ┃ ┃ ┗ 📜 Tailor.tsx    # Processing UI for the Job Description match
   ┃ ┣ 📂 types          # Typescript interfaces mirroring backend Pydantic models
   ┃ ┣ 📜 App.tsx        # React Router layout and navigation
   ┃ ┣ 📜 index.css      # Core Tailwind and Glassmorphism CSS variables
   ┃ ┗ 📜 main.tsx       # Vite React mount point
   ┣ 📜 tailwind.config.js
   ┗ 📜 vite.config.ts   # Backend proxy configuration (/api -> localhost:8000)
```

---

## ⚙️ How to Run Locally

### 1. Start the FastAPI Backend
You need a Google Gemini API Key and Python installed.

```bash
cd backend
python -m venv venv
# Activate venv: `source venv/bin/activate` or `.\venv\Scripts\activate` on Windows
pip install -r requirements.txt

# Rename .env.example to .env and add your GEMINI_API_KEY
cp .env.example .env

# Run the server
cd src
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
> Note: For PDF generation, Windows users may need to install the **GTK3 Runtime** system dependency for WeasyPrint.

### 2. Start the React Frontend
Open a new terminal.

```bash
cd web-frontend
npm install
npm run dev
```

The application will be accessible at `http://localhost:5173`. 
The Vite development server is configured to proxy all `/api/*` requests to the FastAPI backend running on port 8000, avoiding any CORS issues.

---

## 🎨 UI/UX Highlights
- **Vibrant Cyber-Aesthetics:** Deep dark mode `hsl(222.2 84% 4.9%)` paired with glowing, shadow-cast primary buttons.
- **Glassmorphism:** Elegant floating cards leveraging `backdrop-filter: blur()`.
- **Zero-Friction State:** Built-in `Zustand` automatically checkpoints every single typo in your resume form straight to the browser's persistent memory.

## 📜 License
This project is licensed under the MIT License.
