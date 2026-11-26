# Smart Campus AI – CMP Degree College Assistant

An AI-powered chatbot designed to provide students with useful information about CMP Degree College using Retrieval-Augmented Generation (RAG).

## About the Project

Smart Campus AI is an intelligent college assistant that helps students find information related to courses, admissions, academics, examinations, and other college-related queries.

The system uses uploaded college PDF documents as its knowledge base. It retrieves relevant information using semantic search and generates natural-language responses using Google's Gemini API.

## Key Features

- AI-powered conversational chatbot
- Retrieval-Augmented Generation (RAG)
- Multilingual question answering (Hindi, Hinglish and English)
- PDF document processing
- OCR support for scanned PDFs
- Semantic search using ChromaDB
- Incremental document synchronization
- Admin authentication
- Admin dashboard
- FAQ management
- Student chat history using browser Local Storage
- Admin chat archive
- Responsive user interface

## Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | MySQL |
| ORM | Flask-SQLAlchemy |
| AI Model | Google Gemini API |
| Embedding Model | Multilingual Sentence Transformers |
| Vector Database | ChromaDB |
| PDF Processing | PyMuPDF |
| OCR | Tesseract OCR |

## Project Structure

```text

Campus-AI/
│
├── app/
│   ├── models/
│   ├── routes/
│   ├── services/
│   ├── static/
│   │   ├── css/
│   │   ├── images/
│   │   └── js/
│   ├── templates/
│   ├── __init__.py
│   ├── decorators.py
│   └── extensions.py
│
├── data/
│   ├── source_documents/
│   ├── processed_documents/
│   ├── vector_db/
│   ├── chunks.json
│   └── document_manifest.json
│
├── database/
│   ├── sample_data.sql
│   └── schema.sql
│
├── docs/
│   ├── api-documentation.md
│   └── project-notes.md
│
├── tests/
├── create_admin.py
├── process_documents.py
├── run.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md

```

*Note: The structure above is a simplified overview. Some folders may be nested inside `app/` in the actual project.*

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Campuus-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure the required values:

- GEMINI_API_KEY
- SECRET_KEY
- DB_USER
- DB_PASSWORD
- DB_HOST
- DB_PORT
- DB_NAME

Never share your actual API key or database password.

### 5. Configure MySQL

Create the MySQL database and configure its connection details in the `.env` file.

### 6. Install Tesseract OCR

Install Tesseract OCR on Windows and configure its executable path in the document processing service if required.

### 7. Add College Documents

Place the college PDF documents inside:

```text
data/source_documents/
```

The document processing pipeline supports multiple PDFs and nested folders.

### 8. Process Documents

Run:

```bash
python process_documents.py
```

This processes new or modified documents and synchronizes the vector database.

### 9. Create Admin Account

Run:

```bash
python create_admin.py
```

Follow the application's admin creation instructions.

### 10. Start the Application

```bash
python run.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## How It Works

1. College PDF documents are added to the document collection.
2. The system extracts text from the PDFs and uses OCR when required.
3. Extracted text is cleaned and divided into chunks.
4. Sentence Transformers generates multilingual embeddings.
5. Embeddings are stored in ChromaDB.
6. When a student asks a question, the system retrieves relevant document chunks.
7. Gemini generates a response using the retrieved context.

## Project Objective

The main objective of Smart Campus AI is to make college-related information easier to access through an intelligent conversational interface.

## Future Scope

- Student authentication
- More advanced multilingual retrieval
- Additional college services integration
- Improved document management
- Advanced analytics for administrators

## License

This project is developed for academic purposes as a college project.