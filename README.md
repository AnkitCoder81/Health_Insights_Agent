🩺 Health Insights Agent

AI-Powered Blood Report Analyzer using LangGraph, Groq LLaMA 3 & FAISS (RAG)

Health Insights Agent is an end-to-end AI system that extracts, analyzes, and explains blood test reports using Retrieval-Augmented Generation (RAG) and structured LLM reasoning.

It converts raw medical PDFs into structured biomarkers and generates clinically grouped health insights with contextual medical references.

🚀 Features

📄 Extracts biomarkers from blood report PDFs

🧠 Structured schema validation using Pydantic

🔎 FAISS-powered medical guideline retrieval (RAG)

🏥 Clinical Cluster Analysis (grouped reasoning, not simple listing)

💬 Interactive AI-powered follow-up Q&A

⚡ Fast inference using Groq LLaMA 3

🧠 Architecture
LangGraph Workflow

Loader Node → Extract PDF text

Extractor Node → Convert raw text into structured biomarkers

Retriever Node → Fetch relevant medical references (FAISS)

Analyzer Node → Generate grouped clinical insights

Chat Helper → Context-aware follow-up Q&A

🏗 Tech Stack

LangGraph (Agent orchestration)

Groq – LLaMA 3.1 & 3.3

FAISS (Vector Similarity Search)

HuggingFace Embeddings (MiniLM)

Streamlit (Web UI)

Pydantic (Schema validation)

Python 3.10+

📂 Project Structure
agent.py                  # LangGraph AI pipeline
streamlit_app.py          # Streamlit interface
reference_guidelines.pdf  # Medical knowledge base
requirements.txt
.gitignore

⚠️ Disclaimer
This tool is for educational and informational purposes only and does not replace professional medical advice.
