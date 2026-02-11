# # from langgraph.graph import StateGraph, END
# # from typing import TypedDict, List, Optional
# # from langchain_groq import ChatGroq
# # from langchain_huggingface import HuggingFaceEmbeddings
# # from langchain_community.vectorstores import FAISS
# # from langchain_community.document_loaders import PyPDFLoader
# # from langchain_text_splitters import RecursiveCharacterTextSplitter
# # from pydantic import BaseModel, Field
# # from langchain_core.prompts import ChatPromptTemplate
# # from dotenv import load_dotenv
# # import os

# # load_dotenv()

# # llm_fast = ChatGroq(model="llama-3.1-8b-instant", temperature=0)
# # llm_reasoning = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.3)
# # embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# # # --- 1. VECTOR STORE CONFIG ---
# # # Use .env variable or default to "faiss_index"
# # INDEX_PATH = os.getenv("FAISS_INDEX_PATH", "faiss_index")
# # # This should be a PATH TO A PDF for PyPDFLoader, or use PyPDFDirectoryLoader for folders
# # MEDICAL_DOC_FILE = "./reference_guidelines.pdf" 

# # # def get_vector_store():
# # #     if os.path.exists(INDEX_PATH):
# # #         return FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
# # #     else:
# # #         # Check if the reference file exists before loading
# # #         if os.path.exists(MEDICAL_DOC_FILE):
# # #             loader = PyPDFLoader(MEDICAL_DOC_FILE)
# # #             raw_docs = loader.load()
# # #             text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
# # #             split_docs = text_splitter.split_documents(raw_docs)
# # #             vector_store = FAISS.from_documents(split_docs, embeddings)
# # #             vector_store.save_local(INDEX_PATH)
# # #             return vector_store
# # #         else:
# # #             # Fallback if no PDF is found to prevent crashing
# # #             return FAISS.from_texts(["Normal HbA1c is < 5.7%"], embeddings)



# # def get_vector_store():
# #     index_file = os.path.join(INDEX_PATH, "index.faiss")
# #     pkl_file = os.path.join(INDEX_PATH, "index.pkl")

# #     
# #     if os.path.exists(index_file) and os.path.exists(pkl_file):
# #         return FAISS.load_local(
# #             INDEX_PATH,
# #             embeddings,
# #             allow_dangerous_deserialization=True
# #         )

# #     
# #     if os.path.exists(MEDICAL_DOC_FILE):
# #         loader = PyPDFLoader(MEDICAL_DOC_FILE)
# #         raw_docs = loader.load()

# #         splitter = RecursiveCharacterTextSplitter(
# #             chunk_size=1000,
# #             chunk_overlap=150
# #         )
# #         docs = splitter.split_documents(raw_docs)

# #         vector_store = FAISS.from_documents(docs, embeddings)
# #         vector_store.save_local(INDEX_PATH)
# #         return vector_store

# #     # 🟡 Safe fallback
# #     return FAISS.from_texts(
# #         ["Normal HbA1c is < 5.7%"],
# #         embeddings
# #     )



# # # --- 2. THE SCHEMA ---
# # class Biomarker(BaseModel):
# #     name: str = Field(description="Lab test name")
# #     value: str = Field(description="Numerical result")
# #     unit: str = Field(description="Unit, e.g., mg/dL")
# #     flag: Optional[str] = Field(None, description="HIGH, LOW, or NORMAL")

# # class BloodReportSchema(BaseModel):
# #     biomarkers: List[Biomarker]

# # # --- 3. STATE & NODES ---
# # class AgentState(TypedDict):
# #     file_path: str
# #     raw_text: str
# #     structured_data: BloodReportSchema
# #     medical_context: str  # Added this to match your nodes
# #     final_analysis: str

# # def load_pdf_node(state: AgentState):
# #     loader = PyPDFLoader(state['file_path'])
# #     pages = loader.load()
# #     text = "\n".join([page.page_content for page in pages])
# #     return {"raw_text": text}

# # def extract_node(state: AgentState):
# #     structured_llm = llm_fast.with_structured_output(BloodReportSchema)
# #     extraction = structured_llm.invoke(f"Extract lab values from: {state['raw_text']}")
# #     return {"structured_data": extraction}

# # def retrieve_node(state: AgentState):
# #     vector_store = get_vector_store()
# #     abnormal_markers = [b.name for b in state['structured_data'].biomarkers if b.flag in ["HIGH", "LOW"]]
    
# #     if not abnormal_markers:
# #         return {"medical_context": "No significant abnormalities found."}
    
# #     query = f"Medical implications of abnormal {', '.join(abnormal_markers)}"
# #     docs = vector_store.similarity_search(query, k=3)
# #     context_text = "\n".join([d.page_content for d in docs])
# #     return {"medical_context": context_text}

# # def analyze_node(state: AgentState):
# #     prompt_template = ChatPromptTemplate.from_template(
# #         "Analyze these blood report results: {data}. "
# #         "Context from guidelines: {context}. "
# #         "Provide detailed health insights and next steps."
# #     )
# #     chain = prompt_template | llm_reasoning
# #     response = chain.invoke({"data": state['structured_data'], "context": state.get('medical_context', '')})
# #     return {"final_analysis": response.content}

# # # --- 4. GRAPH CONSTRUCTION ---
# # builder = StateGraph(AgentState)
# # builder.add_node("loader", load_pdf_node)
# # builder.add_node("extractor", extract_node)
# # builder.add_node("retriever", retrieve_node)
# # builder.add_node("analyzer", analyze_node)

# # builder.set_entry_point("loader")
# # builder.add_edge("loader", "extractor")
# # builder.add_edge("extractor", "retriever")
# # builder.add_edge("retriever", "analyzer")
# # builder.add_edge("analyzer", END)

# # graph = builder.compile()






# from langgraph.graph import StateGraph, END
# from typing import TypedDict, List, Optional
# from langchain_groq import ChatGroq
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_community.vectorstores import FAISS
# from langchain_community.document_loaders import PyPDFLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_core.prompts import ChatPromptTemplate
# from pydantic import BaseModel, Field
# from dotenv import load_dotenv
# import os, json
# import pandas as pd

# load_dotenv()

# # ------------------ LLMs ------------------
# llm_fast = ChatGroq(model="llama-3.1-8b-instant", temperature=0)
# llm_reasoning = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.3)

# embeddings = HuggingFaceEmbeddings(
#     model_name="sentence-transformers/all-MiniLM-L6-v2"
# )

# # ------------------ FAISS ------------------
# INDEX_PATH = "medical_faiss_store"
# INDEX_FILE = os.path.join(INDEX_PATH, "index.faiss")
# REFERENCE_PDF = "./reference_guidelines.pdf"

# def get_vector_store():
#     if os.path.exists(INDEX_FILE):
#         return FAISS.load_local(
#             INDEX_PATH,
#             embeddings,
#             allow_dangerous_deserialization=True
#         )

#     if os.path.exists(REFERENCE_PDF):
#         loader = PyPDFLoader(REFERENCE_PDF)
#         docs = loader.load()
#         splitter = RecursiveCharacterTextSplitter(
#             chunk_size=1000,
#             chunk_overlap=150
#         )
#         chunks = splitter.split_documents(docs)
#         vs = FAISS.from_documents(chunks, embeddings)
#         vs.save_local(INDEX_PATH)
#         return vs

#     return FAISS.from_texts(
#         ["Normal HbA1c is below 5.7 percent"],
#         embeddings
#     )

# # ------------------ Schema ------------------
# class Biomarker(BaseModel):
#     name: str
#     value: str
#     unit: Optional[str] = ""
#     flag: Optional[str] = None

# class BloodReportSchema(BaseModel):
#     biomarkers: List[Biomarker]

# # ------------------ State ------------------
# class AgentState(TypedDict):
#     file_path: str
#     raw_text: str
#     structured_data: Optional[BloodReportSchema]
#     medical_context: str
#     final_analysis: str

# # ------------------ Helper (IMPORTANT FIX) ------------------
# def biomarkers_to_df(structured_data: Optional[BloodReportSchema]) -> pd.DataFrame:
#     """
#     Always returns a DataFrame with column: Flag
#     If flag missing → NORMAL
#     """
#     if not structured_data or not structured_data.biomarkers:
#         return pd.DataFrame(columns=["Name", "Value", "Unit", "Flag"])

#     rows = []
#     for b in structured_data.biomarkers:
#         rows.append({
#             "Name": b.name,
#             "Value": b.value,
#             "Unit": b.unit or "",
#             "Flag": (b.flag or "NORMAL")
#         })

#     return pd.DataFrame(rows)

# # ------------------ Nodes ------------------
# def load_pdf_node(state: AgentState):
#     loader = PyPDFLoader(state["file_path"])
#     pages = loader.load()
#     text = "\n".join(p.page_content for p in pages)
#     return {"raw_text": text}

# def extract_node(state: AgentState):
#     prompt = f"""
# Extract blood test values in STRICT JSON only.

# Format:
# {{
#   "biomarkers": [
#     {{
#       "name": "Hemoglobin",
#       "value": "13.5",
#       "unit": "g/dL",
#       "flag": "NORMAL"
#     }}
#   ]
# }}

# Text:
# {state["raw_text"]}
# """
#     response = llm_fast.invoke(prompt)

#     try:
#         data = json.loads(response.content)
#         return {"structured_data": BloodReportSchema.parse_obj(data)}
#     except Exception:
#         # fail-safe
#         return {"structured_data": BloodReportSchema(biomarkers=[])}

# def retrieve_node(state: AgentState):
#     df = biomarkers_to_df(state["structured_data"])

#     # SAFE: Flag column always exists now
#     abnormal = df[
#         df["Flag"].str.upper().isin(["HIGH", "LOW"])
#     ]["Name"].tolist()

#     if not abnormal:
#         return {"medical_context": "All biomarkers are within normal range."}

#     vs = get_vector_store()
#     docs = vs.similarity_search(", ".join(abnormal), k=3)
#     context = "\n".join(d.page_content for d in docs)
#     return {"medical_context": context}

# def analyze_node(state: AgentState):
#     prompt = ChatPromptTemplate.from_template("""
# Analyze this blood report:

# {data}

# Medical reference:
# {context}

# Explain in simple language and suggest next steps.
# """)

#     chain = prompt | llm_reasoning
#     res = chain.invoke({
#         "data": state["structured_data"],
#         "context": state["medical_context"]
#     })

#     return {"final_analysis": res.content}

# # ------------------ Graph ------------------
# builder = StateGraph(AgentState)

# builder.add_node("loader", load_pdf_node)
# builder.add_node("extractor", extract_node)
# builder.add_node("retriever", retrieve_node)
# builder.add_node("analyzer", analyze_node)

# builder.set_entry_point("loader")
# builder.add_edge("loader", "extractor")
# builder.add_edge("extractor", "retriever")
# builder.add_edge("retriever", "analyzer")
# builder.add_edge("analyzer", END)

# graph = builder.compile()


import os
from typing import TypedDict, List, Optional
from dotenv import load_dotenv

from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

load_dotenv()

# --- CONFIG ---
llm_fast = ChatGroq(model="llama-3.1-8b-instant", temperature=0)
llm_reasoning = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.2)
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
INDEX_PATH = "medical_faiss_store"
REFERENCE_PDF = "./reference_guidelines.pdf"

# --- VECTOR STORE ---
def get_vector_store():
    if os.path.exists(os.path.join(INDEX_PATH, "index.faiss")):
        return FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
    if os.path.exists(REFERENCE_PDF):
        loader = PyPDFLoader(REFERENCE_PDF); docs = loader.load()
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        chunks = splitter.split_documents(docs)
        vs = FAISS.from_documents(chunks, embeddings); vs.save_local(INDEX_PATH)
        return vs
    return FAISS.from_texts(["Normal HbA1c is < 5.7%"], embeddings)

# --- SCHEMAS ---
class Biomarker(BaseModel):
    name: str; value: str; unit: Optional[str] = ""; flag: Optional[str] = "NORMAL"

class BloodReportSchema(BaseModel):
    biomarkers: List[Biomarker]

class AgentState(TypedDict):
    file_path: str; raw_text: str; structured_data: BloodReportSchema; medical_context: str; final_analysis: str

# --- NODES ---
def load_pdf_node(state: AgentState):
    loader = PyPDFLoader(state["file_path"])
    return {"raw_text": "\n".join(p.page_content for p in loader.load())}

def extract_node(state: AgentState):
    structured_llm = llm_fast.with_structured_output(BloodReportSchema)
    return {"structured_data": structured_llm.invoke(f"Extract all lab results: {state['raw_text']}")}

def retrieve_node(state: AgentState):
    abnormal = [b.name for b in state["structured_data"].biomarkers if b.flag and b.flag.upper() in ["HIGH", "LOW"]]
    if not abnormal: return {"medical_context": "General health looks stable."}
    vs = get_vector_store()
    docs = vs.similarity_search(f"Clinical guide for abnormal {', '.join(abnormal)}", k=3)
    return {"medical_context": "\n".join(d.page_content for d in docs)}

def analyze_node(state: AgentState):
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a Senior Medical Consultant. 
        Your goal is to provide a 'Clinical Cluster' analysis. 
        Instead of just listing values, group them into categories like:
        1. Metabolic/Cardiovascular (Glucose, Lipids, BP)
        2. Hematology/Immune (WBC, Hemoglobin)
        3. Organ Function (Liver/Kidney markers)
        
        Explain WHY these markers being high or low together matters. 
        Use professional yet accessible language."""),
        ("human", "Lab Results: {data}\n\nMedical Reference: {context}")
    ])
    chain = prompt | llm_reasoning
    res = chain.invoke({"data": state["structured_data"], "context": state["medical_context"]})
    return {"final_analysis": res.content}
# --- CHAT HELPER ---
def chat_with_report(query: str, report_data: str, context: str):
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an AI Health Coach. Answer the user's question using their report: {report} and medical context: {context}. Be helpful but always remind them you are an AI, not a doctor."),
        ("human", "{query}")
    ])
    return (prompt | llm_reasoning).invoke({"report": report_data, "context": context, "query": query}).content

# --- GRAPH ---
builder = StateGraph(AgentState)
builder.add_node("loader", load_pdf_node); builder.add_node("extractor", extract_node)
builder.add_node("retriever", retrieve_node); builder.add_node("analyzer", analyze_node)
builder.set_entry_point("loader")
builder.add_edge("loader", "extractor"); builder.add_edge("extractor", "retriever")
builder.add_edge("retriever", "analyzer"); builder.add_edge("analyzer", END)
graph = builder.compile()