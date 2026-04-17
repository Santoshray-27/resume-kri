# <p align="center">🚀 ResumeForge Pro</p>

<p align="center">
  <strong>Next-Generation AI Resume Tailoring Platform</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Architecture-Clean%20%26%20Modular-emerald" alt="Architecture" />
  <img src="https://img.shields.io/badge/Frontend-React%2019%20+%20Vite-blue" alt="Frontend" />
  <img src="https://img.shields.io/badge/Backend-FastAPI%20+%20SQLite-009688" alt="Backend" />
  <img src="https://img.shields.io/badge/AI-Google%20Gemini%202.0-orange" alt="AI" />
</p>

---

## ✨ Overview

ResumeForge Pro is a premium SaaS-level application designed to bridge the gap between job seekers and Applicant Tracking Systems (ATS). By leveraging the power of **Google Gemini 2.0 Flash**, ResumeForge Pro dynamically analyzes job descriptions and optimizes your master resume to highlight the most relevant skills and achievements—all while maintaining the absolute truth of your professional experience.

Featuring a **modern, glassmorphic UI**, **real-time state persistence**, and **advanced neural tailoring**, ResumeForge Pro is built for speed, usability, and results.

---

## 🛠️ Key Features

- 🧠 **Neural Tailoring Engine:** Uses state-of-the-art LLMs to rewrite bullet points for maximum impact.
- 📊 **Real-time ATS Analysis:** Get an instant ATS compatibility score and targeted suggestions.
- 🔒 **Secure Persistence:** Full JWT authentication and SQLite database for your profile and tailoring history.
- 📄 **Multi-Format Export:** Generate ATS-friendly, professional PDF and DOCX files instantly.
- ⚡ **Job Scraper Robustness:** Extract job descriptions from any URL with intelligent retries and caching.
- 🌓 **Adaptive Theme:** Seamless transition between a premium Light mode and a focused Dark mode.
- 📱 **Mobile Optimized:** Fully responsive design built with Tailwind CSS.

---

## 🏗️ Technology Stack

### **Frontend (Web-Frontend)**
- **Framework:** [React 19](https://react.dev/) + [Vite](https://vitejs.dev/)
- **Language:** [TypeScript](https://www.typescriptlang.org/)
- **Styling:** [Tailwind CSS](https://tailwindcss.com/)
- **Animations:** [Framer Motion](https://www.framer.com/motion/)
- **State Management:** [Zustand](https://github.com/pmndrs/zustand)
- **Icons:** [Lucide React](https://lucide.dev/)

### **Backend (Backend)**
- **Framework:** [FastAPI](https://fastapi.tiangolo.com/) (Asynchronous Python)
- **Database:** [SQLite](https://www.sqlite.org/) with [SQLAlchemy ORM](https://www.sqlalchemy.org/)
- **Migrations:** [Alembic](https://alembic.sqlalchemy.org/)
- **AI Engine:** [Google Gemini AI](https://ai.google.dev/)
- **PDF Generation:** [WeasyPrint](https://weasyprint.org/)
- **Auth:** [JWT](https://jwt.io/) with [Passlib](https://passlib.readthedocs.io/)

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- Node.js 18+
- Google Gemini API Key ([Get one here](https://aistudio.google.com/app/apikey))

### 1. Backend Setup
```bash
cd backend
# Create virtual environment
python -m venv venv
source venv/bin/activate # Linux/Mac
# venv\Scripts\activate # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY and SECRET_KEY

# Run database migrations
PYTHONPATH=src alembic upgrade head

# Start the server
PYTHONPATH=src uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup
```bash
cd web-frontend
# Install dependencies
npm install

# Start development server
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) to see the application.

---

## 📂 Project Structure

```text
📦 ResumeForge-Pro
 ┣ 📂 backend
 ┃ ┣ 📂 alembic          # Database migration history
 ┃ ┣ 📂 src
 ┃ ┃ ┣ 📂 app
 ┃ ┃ ┃ ┣ 📂 api          # API Routes (Auth, Resume, Tailor, Applications)
 ┃ ┃ ┃ ┗ 📜 main.py      # Entry point & Middleware
 ┃ ┃ ┣ 📂 models         # DB Models & Pydantic Schemas
 ┃ ┃ ┣ 📂 services       # Business Logic (Gemini, Scraper, PDF Gen)
 ┃ ┃ ┗ 📂 utils          # Helpers (Logging, Auth, Rate Limiting)
 ┃ ┗ 📜 resumeforge.db   # Persistence layer
 ┃
 ┗ 📂 web-frontend
   ┣ 📂 src
   ┃ ┣ 📂 components     # Reusable UI Components
   ┃ ┣ 📂 pages          # View Components (Dashboard, Tailor, History)
   ┃ ┣ 📂 store          # Global State Management
   ┃ ┗ 📜 index.css      # Design System & Variable Definitions
```

---

## 📋 Roadmap

- [x] Full Redesign with Premium UI
- [x] SQLite Persistence Layer
- [x] JWT Authentication System
- [x] Bullet point variant generation
- [ ] Multi-template PDF selection
- [ ] LinkedIn profile deep-scraping
- [ ] Browser extension sync v2.0
- [ ] Application deadline reminders

---

## 📄 License
Licensed under the MIT License.

---
<p align="center">Built with ❤️ for job seekers everywhere.</p>
