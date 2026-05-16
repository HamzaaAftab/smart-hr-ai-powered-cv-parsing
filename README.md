---
title: Smart HR Backend
emoji: 🧠
colorFrom: blue
colorTo: purple
sdk: docker
app_port: 7860
---

# Smart HR – AI-Powered CV Screening System

An intelligent AI-based recruitment and resume screening system that automates the manual hiring process by analyzing Job Descriptions (JDs) and candidate CVs using Large Language Models (LLMs), semantic embeddings, and vector search.

The system extracts structured candidate information from uploaded resumes, compares them semantically against a job description, and ranks candidates based on relevance using cosine similarity.

---

# Features

- Upload multiple CVs at once (PDF, DOCX, Images)
- Automatic resume parsing using LlamaParse
- AI-powered structured data extraction using LLMs
- Semantic embeddings with NVIDIA Embeddings API
- Vector similarity matching using Pinecone
- Candidate ranking based on cosine similarity
- Firebase Firestore integration for candidate records
- Clean REST API architecture
- Fast and scalable backend using FastAPI or Flask

---

# Tech Stack

| Technology | Purpose |
|---|---|
| Python (FastAPI / Flask) | Backend API |
| LlamaParse API | Resume parsing & text extraction |
| LLM | Data cleaning & structured JSON extraction |
| NVIDIA Embeddings API | Semantic embeddings generation |
| Pinecone | Vector database & similarity search |
| Firebase Firestore | Candidate data storage |
| python-dotenv | Environment variable management |

---

# System Architecture

## High-Level Flow

```text
HR Dashboard
     │
     ▼
Upload JD + CVs
     │
     ▼
Backend API (/analyze-cvs)
     │
     ▼
LlamaParse API
(Document Parsing)
     │
     ▼
LLM Processing
(Data Cleaning & Extraction)
     │
     ▼
NVIDIA Embeddings API
(Vector Generation)
     │
     ▼
Pinecone Vector Database
(Cosine Similarity Search)
     │
     ▼
Ranked Candidates
(Response to Frontend)
```

---

# Workflow

## Phase 1: Input & Trigger

1. HR uploads:
   - Job Description (JD)
   - Multiple candidate CVs (up to 10)

2. Frontend sends a `POST` request to:

```http
POST /analyze-cvs
```

with:
- JD text
- Uploaded resume files

---

## Phase 2: Document Parsing

Uploaded CVs are processed using **LlamaParse API**.

The parser:
- Reads PDFs, DOCX, and images
- Handles complex layouts
- Extracts raw text accurately

Example:

```python
raw_text = llama_parser.parse(file)
```

---

## Phase 3: AI Data Extraction

Raw resume text is passed to an LLM with a structured extraction prompt.

### Example Prompt

```text
Extract candidate details strictly in JSON:
{
  "candidate_name": "",
  "total_experience_years": 0,
  "core_skills": [],
  "education": ""
}
```

### Example Output

```json
{
  "candidate_name": "John Doe",
  "total_experience_years": 4,
  "core_skills": ["Python", "FastAPI", "Machine Learning"],
  "education": "BS Computer Science"
}
```

Structured candidate records are then stored in **Firebase Firestore**.

---

# Phase 4: Vectorization

The following data is converted into semantic embeddings:

- Job Description
- Candidate Skills
- Experience Data

Using:

- NVIDIA Embeddings API

Example:

```python
embedding = embedding_model.embed(text)
```

---

# Phase 5: Semantic Matching

Candidate vectors are stored in **Pinecone** with metadata.

### Metadata Example

```json
{
  "candidate_name": "John Doe",
  "firebase_doc_id": "abc123"
}
```

The Job Description embedding is used as a query vector.

Pinecone performs:

- Cosine Similarity Search
- Semantic matching
- Top candidate retrieval

---

# Phase 6: Output & Ranking

The backend:

1. Receives similarity scores
2. Converts them into percentages
3. Sorts candidates in descending order
4. Returns ranked results to frontend

### Example Response

```json
[
  {
    "candidate_name": "John Doe",
    "match_score": "92%",
    "skills": ["Python", "FastAPI", "AI"]
  },
  {
    "candidate_name": "Sarah Khan",
    "match_score": "85%",
    "skills": ["React", "Node.js"]
  }
]
```

---

# API Endpoint

## Analyze CVs

```http
POST /analyze-cvs
```

### Request

| Field | Type |
|---|---|
| job_description | Text |
| cvs | Files[] |

### Response

```json
{
  "success": true,
  "ranked_candidates": []
}
```

---

# Project Structure

```text
smart-hr/
│
├── app/
│   ├── main.py
│   ├── routes/
│   ├── services/
│   ├── parsers/
│   ├── embeddings/
│   ├── database/
│   └── utils/
│
├── uploads/
├── requirements.txt
├── .env
└── README.md
```

---

# Environment Variables

Create a `.env` file:

```env
LLAMA_PARSE_API_KEY=your_key
NVIDIA_API_KEY=your_key
PINECONE_API_KEY=your_key
FIREBASE_CREDENTIALS=your_json_file
```

---

# Installation

## Clone Repository

```bash
git clone https://github.com/your-username/smart-hr.git
cd smart-hr
```

## Create Virtual Environment

```bash
python -m venv venv
```

## Activate Environment

### Windows

```bash
venv\Scripts\activate
```

### Linux / Mac

```bash
source venv/bin/activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Run the Server

## FastAPI

```bash
uvicorn app.main:app --reload
```

## Flask

```bash
python app.py
```

---

# Future Improvements

- JWT Authentication
- HR Analytics Dashboard
- Candidate Recommendation System
- Email Notifications
- Interview Scheduling
- Multi-language CV support
- ATS (Applicant Tracking System) Integration

---

# Use Cases

- Recruitment agencies
- Enterprise HR departments
- Startup hiring automation
- AI-powered ATS platforms

---

# Conclusion

Smart HR significantly reduces manual screening effort by combining AI, semantic search, and vector databases into a scalable recruitment pipeline. The system enables HR teams to quickly identify the best candidates with higher accuracy and efficiency.

---

# License

This project is licensed under the MIT License.