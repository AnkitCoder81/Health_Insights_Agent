# import streamlit as st
# import os
# import tempfile
# import pandas as pd
# from agent import graph  # Import the graph we just built

# # --- CONFIGURATION ---
# st.set_page_config(
#     page_title="HIA: Health Insights Agent",
#     page_icon="🩺",
#     layout="wide"
# )

# # --- CUSTOM CSS FOR MODERN UI ---
# st.markdown("""
#     <style>
#     .main {
#         background-color: #f5f7fa;
#     }
#     .stButton>button {
#         background-color: #4CAF50;
#         color: white;
#         border-radius: 8px;
#     }
#     .report-box {
#         background-color: white;
#         padding: 20px;
#         border-radius: 10px;
#         box-shadow: 0 4px 6px rgba(0,0,0,0.1);
#     }
#     </style>
# """, unsafe_allow_html=True)

# # --- HEADER ---
# st.title("🩺 Health Insights Agent (HIA)")
# st.markdown("### AI-Powered Blood Report Analyzer")
# st.markdown("Upload your lab report (PDF) to get personalized insights powered by **LangGraph & Llama 3**.")

# # --- SIDEBAR ---
# with st.sidebar:
#     st.header("Upload Report")
#     uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")
    
#     st.info("🔒 Your data is processed locally (Embeddings) and securely (Groq).")

# # --- MAIN LOGIC ---
# if uploaded_file is not None:
#     # 1. Save uploaded file to a temporary path (PyPDFLoader needs a file path)
#     with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
#         tmp_file.write(uploaded_file.read())
#         temp_file_path = tmp_file.name

#     st.success("File uploaded successfully! Starting analysis...")

#     # 2. Run the LangGraph Workflow
#     with st.spinner("🤖 HIA is reading, extracting, and analyzing your data..."):
#         try:
#             # Invoke the graph with the file path
#             initial_state = {"file_path": temp_file_path}
#             result = graph.invoke(initial_state)
            
#             # Cleanup temp file
#             os.remove(temp_file_path)
            
#             # --- DISPLAY RESULTS ---
            
#             # A. Structured Data (Table)
#             st.subheader("🧬 Extracted Lab Values")
            
#             # Convert Pydantic objects to a DataFrame for a nice table
#             data_list = [
#                 {
#                     "Test Name": b.name, 
#                     "Value": b.value, 
#                     "Unit": b.unit, 
#                     "Flag": b.flag if b.flag else "Normal"
#                 } 
#                 for b in result['structured_data'].biomarkers
#             ]
            
#             df = pd.DataFrame(data_list)
            
#             # Highlight High/Low values
#             def highlight_abnormal(val):
#                 color = 'red' if val in ['HIGH', 'LOW'] else 'green'
#                 return f'color: {color}; font-weight: bold'
            
#             st.dataframe(df.style.applymap(highlight_abnormal, subset=['Flag']), use_container_width=True)
            
#             # B. Final Analysis (Markdown)
#             st.subheader("🩺 Medical Analysis & Recommendations")
#             with st.container():
#                  st.markdown(f"""
#                  <div class="report-box" style="color: #000000;">
#                  {result['final_analysis']}
#             </div>
#             """, unsafe_allow_html=True)
#             # C. Show Context Used (Debug/Trust)
#             with st.expander("📚 View Medical Knowledge Context (RAG)"):
#                 st.info(result['medical_context'])

#         except Exception as e:
#             st.error(f"An error occurred during analysis: {e}")
#             # Clean up temp file even if error occurs
#             if os.path.exists(temp_file_path):
#                 os.remove(temp_file_path)

# else:
#     st.info("👋 Please upload a PDF report from the sidebar to begin.")

import streamlit as st
import os
import tempfile
import pandas as pd
import re  # Added for regex text cleaning
from fpdf import FPDF
from agent import graph, chat_with_report

# --- PAGE CONFIG ---
st.set_page_config(page_title="HIA | Health Insights Agent", layout="wide", page_icon="🩺")

# --- 🛠️ HELPER: SANITIZE TEXT FOR PDF ---
def sanitize_text(text):
    """
    Cleans text to be compatible with FPDF's standard fonts (Latin-1).
    Removes unsupported Unicode characters and Markdown formatting.
    """
    if not text:
        return ""
    
    # 1. Replace common Unicode characters with safe ASCII alternatives
    replacements = {
        '\u2013': '-',   # En dash
        '\u2014': '--',  # Em dash
        '\u2018': "'",   # Left single quote
        '\u2019': "'",   # Right single quote
        '\u201C': '"',   # Left double quote
        '\u201D': '"',   # Right double quote
        '\u2022': '-',   # Bullet point
        '\u25a0': '-',   # Black square bullet (The one that crashed your app!)
        '\u25cf': '-',   # Black circle bullet
    }
    
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    
    # 2. Remove Markdown bolding (**text**) and italics (*text*)
    # FPDF doesn't render Markdown, so we strip the asterisks to make it look clean.
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Remove bold **
    text = re.sub(r'\*(.*?)\*', r'\1', text)      # Remove italic *
    
    # 3. Final Encode/Decode to ensure total compatibility
    # Any remaining weird characters will be replaced with a '?' instead of crashing
    return text.encode('latin-1', 'replace').decode('latin-1')

# --- PDF GENERATION FUNCTION ---
def generate_pdf_report(analysis_text, biomarkers):
    pdf = FPDF()
    pdf.add_page()
    
    # Title
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "HIA Medical Analysis Report", ln=True, align="C")
    pdf.ln(10)
    
    # 1. Lab Results Table
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "1. Lab Results Summary", ln=True)
    
    # Table Header
    pdf.set_font("Arial", "B", 10)
    pdf.cell(60, 8, "Test Name", 1)
    pdf.cell(30, 8, "Value", 1)
    pdf.cell(30, 8, "Unit", 1)
    pdf.cell(40, 8, "Flag", 1)
    pdf.ln()
    
    # Table Rows
    pdf.set_font("Arial", "", 10)
    for b in biomarkers:
        # Sanitize every field to prevent crashes
        name = sanitize_text(str(b.name))
        val = sanitize_text(str(b.value))
        unit = sanitize_text(str(b.unit))
        flag = sanitize_text(str(b.flag or "NORMAL"))
        
        pdf.cell(60, 8, name, 1)
        pdf.cell(30, 8, val, 1)
        pdf.cell(30, 8, unit, 1)
        pdf.cell(40, 8, flag, 1)
        pdf.ln()
    
    pdf.ln(10)
    
    # 2. AI Clinical Insights
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "2. AI Clinical Insights", ln=True)
    
    pdf.set_font("Arial", "", 11)
    clean_analysis = sanitize_text(analysis_text)
    pdf.multi_cell(0, 7, clean_analysis)
    
    # Footer
    pdf.ln(10)
    pdf.set_font("Arial", "I", 8)
    pdf.multi_cell(0, 5, "DISCLAIMER: Generated by AI. Consult a medical professional for advice.")
    
    return pdf.output(dest='S').encode('latin-1') # Return bytes

# --- SESSION STATE ---
if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# --- HEADER ---
st.title("🩺 Health Insights Agent (HIA)")
st.markdown("### Advanced AI Blood Report Analyzer")
st.divider()

# --- SIDEBAR ---
with st.sidebar:
    st.header("📂 Data Center")
    uploaded_file = st.file_uploader("Upload Lab Report (PDF)", type="pdf")
    
    if st.button("🗑️ Reset Application", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# --- MAIN LOGIC ---
if uploaded_file and not st.session_state.analysis:
    with st.status("🧠 Analyzing Medical Data...", expanded=True) as status:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name
        
        try:
            st.write("Extracting biomarkers...")
            result = graph.invoke({"file_path": tmp_path})
            st.session_state.analysis = result
            status.update(label="✅ Analysis Complete!", state="complete", expanded=False)
        except Exception as e:
            st.error(f"Error: {e}")
        finally:
            if os.path.exists(tmp_path): os.remove(tmp_path)

# --- DISPLAY RESULTS ---
if st.session_state.analysis:
    res = st.session_state.analysis
    
    col1, col2 = st.columns([1, 1.5], gap="large")
    
    with col1:
        st.subheader("🧬 Lab Data")
        # Display simple dataframe
        data_rows = [
            {"Test": b.name, "Value": b.value, "Unit": b.unit, "Flag": b.flag} 
            for b in res["structured_data"].biomarkers
        ]
        st.dataframe(pd.DataFrame(data_rows), use_container_width=True, hide_index=True)

    with col2:
        h_col, b_col = st.columns([2, 1])
        with h_col: 
            st.subheader("💡 Expert Insights")
        with b_col:
            # Generate PDF safely
            try:
                pdf_bytes = generate_pdf_report(res["final_analysis"], res["structured_data"].biomarkers)
                st.download_button(
                    label="📥 Download Report", 
                    data=pdf_bytes, 
                    file_name="HIA_Analysis.pdf", 
                    mime="application/pdf",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"PDF Error: {e}")
        
        st.markdown(f'<div style="background-color:#f9f9f9; padding:20px; border-radius:10px; border-left: 5px solid #4CAF50; color:black;">{res["final_analysis"]}</div>', unsafe_allow_html=True)

    st.divider()
    
    # --- CHAT INTERFACE ---
    st.subheader("💬 Health Assistant Chat")
    
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]): 
            st.markdown(msg["content"])

    if chat_input := st.chat_input("Ask a follow-up question..."):
        st.session_state.chat_history.append({"role": "user", "content": chat_input})
        with st.chat_message("user"): 
            st.markdown(chat_input)
        
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = chat_with_report(chat_input, str(res["structured_data"]), res["medical_context"])
                st.markdown(response)
                st.session_state.chat_history.append({"role": "assistant", "content": response})
else:
    st.info("👋 **Welcome.** Please upload a blood report PDF in the sidebar to get started.")