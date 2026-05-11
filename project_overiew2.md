# Smart HR: AI-Driven Human Resource Management System

## 1. Project Overview & Problem Statement
[cite_start]Manual recruitment HR teams ko overwhelm kar deti hai, jahan recruiters apna bohat zyada waqt irrelevant resumes ko screen karne mein lagate hain, jiski wajah se hiring delays aur higher costs aati hain[cite: 16]. 

[cite_start]**Smart HR** aik intelligent human resource management system hai jo organizational efficiency ko enhance karne ke liye design kiya gaya hai[cite: 7]. [cite_start]Iska core objective AI ko use karte hue CV parsing aur candidate screening ko automate karna hai[cite: 33, 34]. [cite_start]Yeh system candidates ko analyze aur rank karke top 10-20 CVs HR ko display karega, jis se manual effort 80% tak kam ho jayegi[cite: 22, 34].

## 2. Core Technology Stack
Is system ko production-grade standards par build karne ke liye modern, scalable technologies ka istemal kiya ja raha hai:
* **Web Framework (Backend):** FastAPI (Python) - High performance aur async data handling ke liye.
* [cite_start]**Database:** Firebase Firestore (Free Tier) - Real-time NoSQL database clean candidate records store karne ke liye[cite: 25, 50].
* **Document Parsing:** LlamaParse API - Complex PDFs/Images se layout-aware raw text extract karne ke liye.
* **Entity Extraction (NER):** LLM (e.g., Llama-3 / OpenAI) - Raw text ko clean JSON (Skills, Experience) mein convert karne ke liye.
* **Embeddings:** NVIDIA Embeddings API - Text ko high-dimensional vectors mein map karne ke liye.
* **Vector Database:** Pinecone - Vectors store karne aur Cosine Similarity search perform karne ke liye.

---

## 3. System Architecture & Data Flow Blueprint

System ka workflow 6 major stages mein divided hai. Yeh pipeline unstructured data ko actionable insights mein convert karti hai.



### Stage 1: The Input Trigger (Web/Mobile Dashboard)
* HR dashboard par Job Description (JD) text format mein input karta hai.
* [cite_start]Sath hi max 10 candidates ki CVs (PDF, DOCX, ya Image format) upload ki jati hain[cite: 21, 33].
* Frontend `multipart/form-data` ke through FastAPI backend ke `/api/hr/analyze-cvs` endpoint par payload bhejta hai.

### Stage 2: Layout-Aware Parsing
* Backend in CVs ko receive karta hai aur LlamaParse API ko forward karta hai.
* Standard parsers ke bar-aks, LlamaParse document ke multi-column layouts aur tables ko samajh kar accurate unstructured raw text extract karta hai.
* Yeh raw text temporarily backend RAM (memory) mein hold kiya jata hai.

### Stage 3: AI-Powered Data Extraction & Cleaning
* Raw text mein maujood noise ko filter karne ke liye backend aik LLM ko call karta hai.
* **Prompt Instruction:** *"Extract candidate details strictly in JSON: `{"candidate_name": "", "total_experience_years": 0, "core_skills": [], "education": ""}`"*
* [cite_start]System skills, experience, aur education ko accurately extract karta hai[cite: 33].
* Yeh clean, structured JSON data Firebase Firestore mein permanently save kar diya jata hai taake HR analytics aur future reference ke liye available rahe.

### Stage 4: Vectorization (Embedding Generation)
* Clean extracted text (skills & experience) aur Job Description ko NVIDIA Embeddings API ke through mathematical numbers (Vectors) mein convert kiya jata hai.
* Is se model words ke semantic meaning ko samajhta hai (e.g., "React" aur "Next.js" ka relation).

### Stage 5: Semantic Search & Ranking
* Tumhara backend in CV embeddings ko Pinecone (Vector DB) mein metadata (Firestore ID, Name) ke sath upsert karta hai.
* Phir Job Description ki embedding ko as a query Pinecone mein bheja jata hai.
* [cite_start]Pinecone natively **Cosine Similarity** calculate karta hai, yani dekhta hai ke JD ke target vector ke qareeb tareen CV vectors kaunse hain[cite: 21].

### Stage 6: Dashboard Output & Evaluation
* Pinecone backend ko similarity scores (e.g., 0.92, 0.85) return karta hai.
* [cite_start]Backend in scores ki base par top candidates ko rank karta hai aur Firebase mein unke records update karta hai[cite: 34].
* [cite_start]Final JSON response frontend ko deliver hota hai, jahan HR ko scores aur extracted skills ke sath ranked candidates display ho jate hain[cite: 22].

---
