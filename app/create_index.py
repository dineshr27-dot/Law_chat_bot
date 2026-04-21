from dotenv import load_dotenv
load_dotenv()

import os
import re

from langchain_community.document_loaders import CSVLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# -------------------------
# PATH SETUP
# -------------------------
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_PATH = os.path.join(BASE_DIR, "data")

# -------------------------
# CLEAN TEXT
# -------------------------
def clean_text(text):
    text = re.sub(r'\s+', ' ', text)
    text = text.replace("Sec.", "Section")
    text = text.replace("IPC", "Indian Penal Code")
    return text.strip()

# -------------------------
# LOAD CSV
# -------------------------
csv_path = os.path.join(DATA_PATH, "legal_dataset.csv")

if not os.path.exists(csv_path):
    raise FileNotFoundError(f"❌ CSV not found: {csv_path}")

print("📄 Loading CSV...")
csv_docs = CSVLoader(file_path=csv_path).load()

for doc in csv_docs:
    doc.page_content = clean_text(doc.page_content)

# -------------------------
# LOAD PDFs
# -------------------------
pdf_files = ["ipc.pdf", "it_act.pdf", "ndps.pdf"]
pdf_docs = []

print("📚 Loading PDFs...")

for file in pdf_files:
    path = os.path.join(DATA_PATH, file)

    if os.path.exists(path):
        loaded_docs = PyPDFLoader(path).load()

        for doc in loaded_docs:
            doc.page_content = clean_text(doc.page_content)

        pdf_docs.extend(loaded_docs)
        print(f"✅ Loaded {file}")

    else:
        print(f"⚠ Missing: {file}")

# -------------------------
# COMBINE
# -------------------------
documents = csv_docs + pdf_docs

if not documents:
    raise ValueError("❌ No documents loaded")

print(f"📦 Total Documents Loaded: {len(documents)}")

# -------------------------
# SPLIT DOCUMENTS
# -------------------------
splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=150,
    separators=["\n\n", "\n", ".", " "]
)

docs = splitter.split_documents(documents)

print(f"✂ Created {len(docs)} chunks")

# -------------------------
# EMBEDDINGS
# -------------------------
print("🧠 Loading Embedding Model...")

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={
        "device": "cpu"
    },
    encode_kwargs={
        "normalize_embeddings": True
    }
)

# -------------------------
# CREATE FAISS
# -------------------------
print("🔍 Creating FAISS Index...")

vectorstore = FAISS.from_documents(docs, embeddings)

# -------------------------
# SAVE FAISS
# -------------------------
FAISS_PATH = os.path.join(BASE_DIR, "faiss_index")

vectorstore.save_local(FAISS_PATH)

print("✅ Improved FAISS index created successfully")
print(f"📁 Saved at: {FAISS_PATH}")