from flask import Flask, render_template, request, jsonify, redirect, session
from dotenv import load_dotenv
import os
from datetime import datetime

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq

load_dotenv()

app = Flask(__name__)
app.secret_key = "secret123"

# -------------------------
# CHECK API KEY
# -------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("❌ Add GROQ_API_KEY in .env")

# -------------------------
# TEMP STORAGE
# -------------------------
users = []
chat_history = []

# -------------------------
# PATH
# -------------------------
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
FAISS_PATH = os.path.join(BASE_DIR, "..", "faiss_index")

# -------------------------
# EMBEDDINGS
# -------------------------
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

# -------------------------
# LOAD FAISS
# -------------------------
retriever = None

if os.path.exists(FAISS_PATH):
    try:
        vectorstore = FAISS.load_local(
            FAISS_PATH,
            embeddings,
            allow_dangerous_deserialization=True
        )

        retriever = vectorstore.as_retriever(
            search_kwargs={"k": 3}
        )

        print("✅ FAISS loaded successfully")

    except Exception as e:
        print("❌ FAISS Load Error:", e)

else:
    print("⚠️ FAISS not found — fallback LLM mode only")

# -------------------------
# LLM
# -------------------------
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0
)

# -------------------------
# SAFE FIELD EXTRACTOR
# -------------------------
def extract(text, label):
    try:
        part = text.split(label, 1)[1]
        return part.split("\n")[0].strip()
    except:
        return "N/A"

# -------------------------
# ROUTES
# -------------------------
@app.route("/")
def login_page():
    return render_template("login.html")


@app.route("/signup")
def signup_page():
    return render_template("signup.html")


@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("username")
    password = request.form.get("password")

    for user in users:
        if user["email"] == email and user["password"] == password:
            session["user"] = email
            return redirect("/dashboard")

    return "❌ Invalid login"


@app.route("/signup", methods=["POST"])
def signup():
    users.append({
        "email": request.form.get("email"),
        "password": request.form.get("password")
    })
    return redirect("/")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/chat")
def chat():
    return render_template("index.html")


@app.route("/history")
def history():
    return render_template("history.html", chats=chat_history)

# -------------------------
# CHAT API
# -------------------------
@app.route("/chat_api", methods=["POST"])
def chat_api():
    data = request.get_json()
    question = data.get("message", "").strip()

    if not question:
        return jsonify({
            "response": "Please enter your legal question."
        })

    try:
        docs = []

        if retriever is not None:
            docs = retriever.invoke(question)

        context = "\n".join(
            [doc.page_content for doc in docs[:3]]
        ) if docs else ""

        prompt = f"""
You are an expert Indian legal assistant.

TASK:

Determine whether the user's message relates to ANY legal topic.

Treat the query as LEGAL if it involves:
- criminal law
- civil law
- consumer rights
- workplace rights
- employment disputes
- property matters
- registration/legal procedure
- contracts/agreements
- harassment/discrimination
- online fraud/cybercrime
- family/marriage/divorce law
- constitutional/legal rights
- regulations/compliance
- penalties/fines/offenses
- police/court/legal complaint process

If the message is casual conversation / greeting / unrelated chit-chat:
Return EXACTLY:
NON_LEGAL: What is your legal question?

If legal:
Return STRICTLY in this format:

Law:
Section:
Offense:
Punishment:
Fine:
Explanation:
Advice:

IMPORTANT:
- Never leave any field blank.
- If unknown, write N/A.
- Use context when relevant.
- If context insufficient, use general Indian legal knowledge.

Context:
{context}

Question:
{question}
"""

        response = llm.invoke(prompt)
        text = response.content if hasattr(response, "content") else str(response)

        # -------------------------
        # NON LEGAL RESPONSE
        # -------------------------
        if text.startswith("NON_LEGAL:"):
            simple_reply = text.replace(
                "NON_LEGAL:", ""
            ).strip()

            chat_history.append({
                "question": question,
                "answer": simple_reply,
                "time": datetime.now().strftime("%H:%M")
            })

            return jsonify({
                "response": simple_reply
            })

        # -------------------------
        # LEGAL RESPONSE
        # -------------------------
        result = {
            "law": extract(text, "Law:"),
            "section": extract(text, "Section:"),
            "offense": extract(text, "Offense:"),
            "punishment": extract(text, "Punishment:"),
            "fine": extract(text, "Fine:"),
            "explanation": extract(text, "Explanation:"),
            "advice": extract(text, "Advice:")
        }

        chat_history.append({
            "question": question,
            "answer": result,
            "time": datetime.now().strftime("%H:%M")
        })

        return jsonify(result)

    except Exception as e:
        print("❌ FULL ERROR:", e)

        return jsonify({
            "response": "Server error occurred."
        })

# -------------------------
# RUN
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)