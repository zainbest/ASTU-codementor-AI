# ASTU CodeMentor AI

### An AI-Powered Academic Learning, Programming Practice & Examination Platform for Adama Science and Technology University

\<p align="center">
&#x20; \<strong>Learn • Practice • Evaluate • Improve\</strong>
\</p>

ASTU CodeMentor AI is an intelligent academic learning platform designed to help university students understand programming concepts, practice problem-solving, prepare for examinations, and monitor their academic progress.

The platform combines **Retrieval-Augmented Generation (RAG)**, AI-powered tutoring, automated examination generation and grading, persistent learning history, and student analytics in one integrated application.

It is initially designed around ASTU programming-related courses, including Python, C++, and Data Structures and Algorithms (DSA).

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Key Features](#key-features)
3. [System Architecture](#system-architecture)
4. [Technology Stack](#technology-stack)
5. [Project Structure](#project-structure)
6. [Getting Started](#getting-started)
7. [Environment Configuration](#environment-configuration)
8. [Running the Application](#running-the-application)
9. [API Documentation](#api-documentation)
10. [Database and Data Storage](#database-and-data-storage)
11. [How the RAG System Works](#how-the-rag-system-works)
12. [Examination System](#examination-system)
13. [Student Analytics](#student-analytics)
14. [GitHub Development Workflow](#github-development-workflow)
15. [Security and Data Protection](#security-and-data-protection)
16. [Future Improvements](#future-improvements)
17. [Contributing](#contributing)
18. [License](#license)

---

## Project Overview

Programming education requires more than memorizing syntax. Students need explanations, practical examples, problem-solving exercises, feedback, and continuous assessment.

Traditional learning resources do not always provide personalized assistance or immediate feedback.

ASTU CodeMentor AI addresses these challenges through an AI-powered learning environment that combines academic materials with intelligent tutoring.

### Main Objectives

- Provide accessible AI-powered programming assistance.
- Help students understand programming concepts step by step.
- Support examination preparation through automatically generated practice questions.
- Evaluate student answers and provide meaningful feedback.
- Maintain learning and examination history.
- Monitor learning activity and academic performance.
- Encourage consistent study habits and independent problem-solving.

### Supported Learning Subjects

| Subject | Description                                                                                |
| ------- | ------------------------------------------------------------------------------------------ |
| Python  | Programming fundamentals, syntax, functions, loops, and problem-solving                    |
| C++     | Programming concepts, control structures, functions, and implementation                    |
| DSA     | Data structures, algorithms, searching, sorting, complexity analysis, and related concepts |

---

## Key Features

### 1. AI Learning Mode

An interactive programming tutor designed to explain concepts clearly and help students learn progressively.

Features include:

- Ask programming questions in natural language.
- Receive beginner-friendly explanations.
- Explore programming concepts step by step.
- Understand code examples and their outputs.
- Request help with debugging.
- Learn using relevant academic materials.
- Access retrieved source references where available.

### 2. AI Examination System

A practice examination environment that helps students prepare for university assessments.

Supported question formats include:

- Multiple-choice questions (MCQ).
- True or False.
- Short-answer questions.
- Code-tracing questions.

Features include:

- Generate practice examinations by subject and topic.
- Select examination question counts and formats.
- Complete examinations using a countdown timer.
- Submit answers for automatic evaluation.
- Receive marks and explanations.
- Review mistakes and understand correct answers.

**Note:** Questions are AI-generated practice materials and are not represented as official ASTU examination papers.

### 3. AI Agent Mode

A conversational AI assistant for programming and academic problem-solving.

Features include:

- Natural-language conversations.
- Programming explanations.
- Code assistance and debugging.
- Follow-up questions.
- Conversation history.
- Reopen previous conversations.
- Search saved conversations.
- Rename conversations.
- Delete conversations.
- Start new conversations.

### 4. Persistent Student Progress

The platform stores student activity using SQLite.

Tracked information includes:

- Learning activity.
- Examination attempts.
- Examination results.
- Subject activity.
- Historical student records.

Progress is designed to remain available after closing and reopening the application.

### 5. Student Analytics Dashboard

An overview of student learning activity and performance.

Analytics features include:

- Weekly learning and examination activity.
- Learning streaks.
- Course activity for Python, C++, and DSA.
- Examination score trends.
- Daily and weekly study goals.
- Achievements and milestones.
- Recent activity.

Statistics are based on recorded activity rather than manually invented performance figures.

### 6. Global Search

A dashboard search interface for navigating platform features.

It supports searching for application sections and available subjects, with matching results and navigation actions.

---

## System Architecture

ASTU CodeMentor AI uses a frontend-backend architecture.

```text
                   ASTU CodeMentor AI
                           |
             +-------------+-------------+
             |                           |
        Frontend                    Backend
         Next.js                     FastAPI
             |                           |
      User Interface              Application APIs
             |                           |
     +-------+-------+           +-------+-------+
     |       |       |           |       |       |
 Dashboard Learning Examination  RAG    Agent   Exam
     |       |       |           |       |       |
     +-------+-------+           +-------+-------+
                                         |
                               Retrieval System
                                         |
                                  ChromaDB
                                         |
                               Academic Knowledge
                               Python / C++ / DSA

                         Persistent Storage
                                SQLite
                                  |
                     +------------+------------+
                     |                         |
                Student Progress         Agent History
                     |
                Analytics Data
```

### Main Components

| Component             | Responsibility                                   |
| --------------------- | ------------------------------------------------ |
| Next.js frontend      | User interface and navigation                    |
| FastAPI backend       | API endpoints and application logic              |
| LlamaIndex            | RAG orchestration and retrieval                  |
| ChromaDB              | Vector database for academic knowledge           |
| Sentence Transformers | Text embeddings                                  |
| SQLite                | Persistent student activity and history          |
| AI language model     | Explanations, responses, and generated questions |

---

## Technology Stack

### Frontend

- Next.js
- React
- TypeScript
- CSS

### Backend

- Python
- FastAPI
- Uvicorn

### Artificial Intelligence

- Retrieval-Augmented Generation (RAG)
- LlamaIndex
- Sentence Transformers
- Hugging Face embedding models
- Compatible language-model API

### Databases

- ChromaDB
- SQLite

### Development Tools

- Visual Studio Code
- Git
- GitHub
- PowerShell
- Node.js
- Python virtual environments

---

## Project Structure

The main project structure is organized as follows:

```text
astu_codementor_ai/
│
├── backend/
│   └── main.py
│
├── frontend/
│   ├── public/
│   │   └── images/
│   │
│   ├── src/
│   │   └── app/
│   │       ├── page.tsx
│   │       ├── globals.css
│   │       ├── layout.tsx
│   │       └── favicon.ico
│   │
│   ├── package.json
│   └── package-lock.json
│
├── src/
│   ├── agent.py
│   ├── agent_history_store.py
│   ├── analytics_store.py
│   ├── progress_store.py
│   ├── learning_mode.py
│   └── exam_mode.py
│
├── data/
│   └── raw/
│       ├── python/
│       ├── cpp/
│       └── dsa/
│
├── storage/
│   └── student_progress.sqlite3
│
├── .env
├── .gitignore
├── requirements.txt
├── app.py
├── api_client.py
└── README.md
```

Some generated databases, caches, and local development files are intentionally excluded from version control.

---

## Getting Started

Follow these instructions to run the project locally.

### Prerequisites

Install the following software:

| Software        | Purpose                   |
| --------------- | ------------------------- |
| Python          | Backend and AI processing |
| Node.js and npm | Frontend development      |
| Git             | Version control           |
| VS Code         | Development environment   |

You also need valid credentials for whichever language-model provider is configured in your environment.

### 1. Clone the Repository

```bash
git clone https://github.com/zainbest/ASTU-codementor-AI.git
```

Navigate into the project:

```bash
cd ASTU-codementor-AI
```

### 2. Create a Python Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use the Python executable inside the environment directly.

### 3. Install Backend Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Add the credentials and model configuration required by the existing backend and AI provider.

Do not commit real API keys or passwords to GitHub.

### 5. Install Frontend Dependencies

```powershell
cd frontend
npm install
```

---

## Running the Application

The backend and frontend run in separate terminals.

### Backend

From the project root:

```powershell
cd C:\ASTU_CM\astu_codementor_ai

python -m uvicorn backend.main:app --reload
```

Backend address:

`http://127.0.0.1:8000`

### Frontend

Open another terminal:

```powershell
cd C:\ASTU_CM\astu_codementor_ai\frontend

npm run dev
```

Frontend address:

`http://localhost:3000`

### API Documentation

After starting the backend, open:

`http://127.0.0.1:8000/docs`

FastAPI provides interactive API documentation for testing supported endpoints.

---

## API Documentation

The backend exposes the following main endpoints:

| Method | Endpoint              | Purpose                         |
| ------ | --------------------- | ------------------------------- |
| GET    | `/`                   | API root                        |
| GET    | `/health`             | Backend health check            |
| POST   | `/api/learning/ask`   | Submit a learning question      |
| POST   | `/api/exams/generate` | Generate a practice examination |
| POST   | `/api/exams/grade`    | Evaluate examination answers    |
| POST   | `/api/agent/chat`     | Communicate with the AI Agent   |

The API documentation at `/docs` provides the available request parameters, schemas, and response structures.

---

## Database and Data Storage

The project uses two complementary storage technologies.

### ChromaDB

ChromaDB stores vector representations of academic learning materials.

It supports semantic retrieval for the RAG learning system.

### SQLite

SQLite provides persistent storage for student-related information.

It supports:

- Learning records.
- Examination history.
- Student progress.
- AI Agent conversations.
- Analytics-related information.

The local database is stored under:

```text
storage/student_progress.sqlite3
```

The application may initialize or update database tables when it starts.

**Important:** Keep a backup of your SQLite database before making significant database changes.

---

## How the RAG System Works

Retrieval-Augmented Generation allows the AI system to use relevant academic materials when generating answers.

The general workflow is:

1. Academic documents are collected.
2. Documents are processed and divided into smaller chunks.
3. Text embeddings are generated.
4. Embeddings are stored in ChromaDB.
5. A student submits a question.
6. The system retrieves relevant academic content.
7. Retrieved context is supplied to the language model.
8. The model generates an answer using the available context.
9. Source references are included where supported.

This approach helps connect AI-generated explanations with the academic knowledge base.

---

## Examination System

The examination module provides automatically generated programming practice questions.

The workflow includes:

1. Select a subject.
2. Choose a topic.
3. Configure the examination.
4. Generate questions.
5. Answer the questions.
6. Submit the examination.
7. Evaluate answers.
8. Display results and feedback.
9. Save examination activity for progress tracking.

The system supports objective and written question formats.

The examination module is intended for learning and self-assessment. It does not replace official university examinations or instructor assessment.

---

## Student Analytics

The analytics system transforms saved learning activity into meaningful progress information.

### Learning Activity

Tracks recorded learning interactions and study activity.

### Course Activity

Organizes activity across:

- Python
- C++
- Data Structures and Algorithms

### Examination Performance

Uses saved examination results to calculate performance statistics and visualize score trends.

### Study Goals

Provides daily and weekly learning targets.

### Achievements

Recognizes milestones based on recorded student activity.

Analytics depend on available saved records. Historical activity that was not previously stored cannot automatically be reconstructed.

---

## GitHub Development Workflow

Check your current changes:

```bash
git status
```

Stage project source files:

```bash
git add backend src frontend
```

Commit your changes:

```bash
git commit -m "Update ASTU CodeMentor AI"
```

Push to GitHub:

```bash
git push origin main
```

Before pushing, verify that private files, API credentials, local databases, backups, and generated course data are excluded.

---

## Security and Data Protection

The following practices are recommended:

- Never publish API keys.
- Keep `.env` out of Git.
- Do not commit private student records.
- Exclude local SQLite databases from public repositories.
- Back up persistent student data.
- Restrict production API access appropriately.
- Configure CORS for trusted frontend origins.
- Add authentication and authorization before multi-user deployment.

The current local development setup should not be considered a production-ready multi-user deployment without additional security configuration.

---

## Future Improvements

Potential future development directions include:

- Student authentication and individual accounts.
- Multi-user database support.
- Instructor and administrator dashboards.
- More academic subjects.
- Improved personalized learning recommendations.
- Advanced examination analytics.
- More detailed code execution and debugging tools.
- Mobile-responsive enhancements.
- Cloud deployment.
- Integration with university learning resources.

---

## Contributing

Contributions, suggestions, and improvements are welcome.

A typical contribution workflow:

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Test the frontend and backend.
5. Commit your changes.
6. Submit a pull request.

---

## Project Information

**Project:** ASTU CodeMentor AI

**Institutional focus:** Adama Science and Technology University (ASTU)

**Project category:** Artificial Intelligence / Educational Technology / Software Engineering

**Primary purpose:** AI-powered programming education and examination preparation.

**GitHub:** [https://github.com/zainbest/ASTU-codementor-AI](https://github.com/zainbest/ASTU-codementor-AI)

---

## Author

**Hayder Abas**

Student and developer interested in software engineering, artificial intelligence, programming education, and innovative digital solutions.

---

## Acknowledgment

ASTU CodeMentor AI is developed with the goal of supporting programming education and making intelligent academic assistance more accessible to university students.

**Learn continuously. Practice intelligently. Build confidently.**

---

\<p align="center">   \<strong>ASTU CodeMentor AI\</strong>\<br>   An intelligent companion for programming education. \</p>
