import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# ----------------- Full width page -----------------
st.set_page_config(layout="wide")

# Suspicious keywords
suspicious_keywords = [
    "login", "verify", "account", "password", "urgent",
    "click", "bank", "prize", "payment", "alert"
]

# ----------------- Custom Theme & Responsive Title -----------------
st.markdown("""
    <style>
    .stApp {
        background-color: #87CEEB;  /* Sky Blue */
        font-family: 'Roboto', sans-serif;
        font-size: 22px;
    }
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Orbitron', sans-serif;
    }
    .stRadio label, .stTextInput label, .stTextArea label {
        color: #000080 !important; /* Navy Blue */
        font-weight: bold;
        font-size: 26px !important;
    }
    .stTextInput>div>div>input, .stTextArea textarea {
        background-color: #FFFFFF !important;
        color: #00FF00 !important;  /* Neon Green text */
        border: 2px solid #000000 !important;
        font-size: 22px !important;
    }
    .stButton button, .stDownloadButton button {
        color: #FF4500 !important;
        background-color: #F0FFFF !important;
        border: 2px solid #FF4500;
        border-radius: 8px;
        font-weight: bold;
        font-size: 22px !important;
        padding: 12px 24px !important;
    }
    .navy-text {
        color: #000080;
        font-weight: bold;
        font-size: 22px;
    }
    .stDataFrame table {
        background-color: #FFFFFF !important;
        color: #000080 !important;
        border: 2px solid #000000 !important;
        font-size: 16px !important;
        border-spacing: 0 8px !important;
        transition: transform 0.2s ease-in-out;
    }
    .stDataFrame table:hover {
        transform: scale(1.02);
    }
    .stDataFrame th {
        background-color: #000000 !important;
        color: #000080 !important;
        font-size: 18px !important;
        border: 2px solid #000000 !important;
    }
    .block-container {
        padding: 40px 80px 40px 80px;
    }

    /* Responsive Title */
    .responsive-title {
        font-family: 'Orbitron', sans-serif;
        display: flex;
        align-items: center;
        gap: 10px;
        color: #000000;
        flex-wrap: nowrap;
    }
    .responsive-title span {
        background-color: #4682B4;
        padding: 3px 8px;
        border-radius: 8px;
        font-size: 1.2em;
    }
    @media (max-width: 768px) {
        .responsive-title { font-size: 20px; }
        .responsive-title span { font-size: 18px; padding: 2px 6px; }
    }
    @media (max-width: 480px) {
        .responsive-title { font-size: 16px; }
        .responsive-title span { font-size: 14px; padding: 2px 5px; }
    }
    </style>
""", unsafe_allow_html=True)

# ----------------- Responsive Title -----------------
st.markdown("""
    <h1 class="responsive-title">
        <span>🛡️</span>
        Advanced Phishing Detection Tool
    </h1>
""", unsafe_allow_html=True)

# ----------------- Input Mode -----------------
mode = st.radio("Select Input Mode:", ("Single URL/Email", "Bulk URLs/Emails"))

# ----------------- Storage -----------------
results = []

# ----------------- Phishing Check Function -----------------
def check_phishing(text):
    found_words = [w for w in suspicious_keywords if w in text.lower()]
    count = len(found_words)
    if count == 0:
        probability = 0
        status = "Safe ✅"
    else:
        probability = (count / len(suspicious_keywords)) * 100
        status = "Unsafe ⚠️"
    return status, probability, found_words

# ----------------- Single Mode -----------------
if mode == "Single URL/Email":
    user_input = st.text_input("Enter URL or Email content:")
    if st.button("Check"):
        status, probability, found_words = check_phishing(user_input)

        color = "green" if status == "Safe ✅" else "red"
        st.markdown(f"<p style='color:{color}; font-weight:bold; font-size:22px;'>Status: {status}</p>", unsafe_allow_html=True)
        st.markdown(f"<p style='color:{color}; font-weight:bold; font-size:22px;'>Phishing Probability: {probability:.2f}%</p>", unsafe_allow_html=True)

        if found_words:
            st.markdown(f"<p style='color:{color}; font-weight:bold; font-size:22px;'>Suspicious Keywords Found: {', '.join(found_words)}</p>", unsafe_allow_html=True)

        st.markdown(f"<p class='navy-text'>Entered Text: {user_input}</p>", unsafe_allow_html=True)

        results.append({
            "Text": user_input,
            "Status": status,
            "Probability": probability,
            "Keywords": ", ".join(found_words),
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

# ----------------- Bulk Mode -----------------
else:
    bulk_input = st.text_area("Enter multiple URLs/Emails (one per line):", height=250)
    if st.button("Check Bulk"):
        for line in bulk_input.splitlines():
            status, probability, found_words = check_phishing(line)
            results.append({
                "Text": line,
                "Status": status,
                "Probability": probability,
                "Keywords": ", ".join(found_words),
                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
        st.markdown(f"<p class='navy-text'>Processed {len(results)} items!</p>", unsafe_allow_html=True)

# ----------------- Display Results -----------------
if results:
    df = pd.DataFrame(results)
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("<p class='navy-text'>Results Table</p>", unsafe_allow_html=True)
        st.dataframe(df)
        csv = df.to_csv(index=False).encode()
        st.download_button(
            label="Download Results as CSV",
            data=csv,
            file_name='phishing_results.csv',
            mime='text/csv',
        )
    
    with col2:
        st.markdown("<p class='navy-text'>Safe vs Unsafe Chart</p>", unsafe_allow_html=True)
        counts = df['Status'].value_counts()
        for label in ["Safe ✅", "Unsafe ⚠️"]:
            if label not in counts:
                counts[label] = 0
        counts = counts[["Safe ✅", "Unsafe ⚠️"]]
        colors = ["#32CD32", "#FF4C4C"]
        
        fig, ax = plt.subplots(figsize=(3,3))
        explode = (0.05, 0.05)
        ax.pie(counts, labels=counts.index, autopct='%1.1f%%', colors=colors, explode=explode)
        st.pyplot(fig)
