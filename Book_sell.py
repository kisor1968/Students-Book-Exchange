import base64
from datetime import datetime
from io import BytesIO
import random
import re
from zoneinfo import ZoneInfo
import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
import qrcode
import streamlit as st
from PIL import Image

# --- Page Configuration ---
st.set_page_config(
    page_title="PJC Textbook Exchange", page_icon="📚", layout="wide"
)


def set_background(image_file):
  try:
    with open(image_file, "rb") as f:
      encoded_string = base64.b64encode(f.read()).decode()
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/jpeg;base64,{encoded_string}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        [data-testid="stHeader"] {{
            background-color: rgba(0,0,0,0) !important;
        }}
        .main {{
            background-color: transparent !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
  except Exception:
    pass


set_background("background.png")

# --- Global Custom CSS for Attractive 3D Animated UI ---
st.markdown(
    """
    <style>
    /* ========== Modern Typography & Base ========== */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Playfair Display', serif !important;
    }

    /* ========== Glassmorphism Cards ========== */
    .glass-card {
        background: rgba(255, 255, 255, 0.18);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.35);
        box-shadow: 0 8px 32px rgba(20, 90, 50, 0.15);
        padding: 1.5rem;
        margin-bottom: 1.2rem;
        transition: all 0.45s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        transform-style: preserve-3d;
        perspective: 1000px;
    }
    
    .glass-card:hover {
        transform: translateY(-8px) rotateX(2deg) scale(1.01);
        box-shadow: 0 20px 40px rgba(20, 90, 50, 0.25);
        border-color: rgba(20, 90, 50, 0.4);
    }

    /* ========== 3D Book Card ========== */
    .book-3d-card {
        background: linear-gradient(145deg, rgba(255,255,255,0.92), rgba(245,250,245,0.85));
        border-radius: 18px;
        padding: 1.4rem;
        margin-bottom: 1.5rem;
        box-shadow: 
            0 10px 30px rgba(0,0,0,0.08),
            0 1px 3px rgba(0,0,0,0.05),
            inset 0 1px 0 rgba(255,255,255,0.8);
        border: 1px solid rgba(20, 90, 50, 0.12);
        transition: all 0.5s cubic-bezier(0.23, 1, 0.32, 1);
        transform-style: preserve-3d;
        position: relative;
        overflow: hidden;
    }
    
    .book-3d-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 4px;
        background: linear-gradient(90deg, #145A32, #27AE60, #145A32);
        background-size: 200% 100%;
        animation: shimmer 3s ease-in-out infinite;
    }
    
    .book-3d-card:hover {
        transform: translateY(-12px) rotateY(-3deg) scale(1.015);
        box-shadow: 
            0 25px 50px rgba(20, 90, 50, 0.2),
            0 10px 20px rgba(0,0,0,0.08);
    }

    @keyframes shimmer {
        0% { background-position: 200% 0; }
        100% { background-position: -200% 0; }
    }

    /* ========== Floating & Exchange Animations ========== */
    @keyframes float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        50% { transform: translateY(-14px) rotate(2deg); }
    }
    
    @keyframes float-slow {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    @keyframes float-left {
        0%, 100% { transform: translate(0, 0) rotate(-5deg); }
        50% { transform: translate(-12px, -18px) rotate(5deg); }
    }
    
    @keyframes float-right {
        0%, 100% { transform: translate(0, 0) rotate(5deg); }
        50% { transform: translate(12px, -16px) rotate(-5deg); }
    }
    
    @keyframes bounce-book {
        0%, 100% { transform: translateY(0) scale(1); }
        30% { transform: translateY(-18px) scale(1.08); }
        50% { transform: translateY(-8px) scale(1.03); }
        70% { transform: translateY(-14px) scale(1.06); }
    }
    
    @keyframes exchange-arrow {
        0% { transform: translateX(-8px); opacity: 0.5; }
        50% { transform: translateX(8px); opacity: 1; }
        100% { transform: translateX(-8px); opacity: 0.5; }
    }
    
    @keyframes gradient-shift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    @keyframes pulse-glow {
        0%, 100% { box-shadow: 0 0 0 0 rgba(39, 174, 96, 0.4); }
        50% { box-shadow: 0 0 20px 8px rgba(39, 174, 96, 0.15); }
    }
    
    @keyframes sparkle {
        0%, 100% { opacity: 0.3; transform: scale(0.8); }
        50% { opacity: 1; transform: scale(1.2); }
    }
    
    .float-anim {
        animation: float 5s ease-in-out infinite;
    }
    
    .float-slow {
        animation: float-slow 6s ease-in-out infinite;
    }

    /* ========== Colourful Animated Hero Header ========== */
    .hero-3d {
        background: linear-gradient(125deg, 
            #0d4a2a 0%, 
            #1a7a45 20%, 
            #27ae60 40%, 
            #2ecc71 55%, 
            #f39c12 75%, 
            #e67e22 90%, 
            #8B6914 100%);
        background-size: 300% 300%;
        animation: gradient-shift 12s ease infinite;
        border-radius: 24px;
        padding: 1.8rem 1.8rem 1.6rem;
        margin-bottom: 1.5rem;
        position: relative;
        overflow: hidden;
        box-shadow: 
            0 20px 50px rgba(20, 90, 50, 0.4),
            0 0 0 1px rgba(255,255,255,0.15) inset;
        transform-style: preserve-3d;
        min-height: 160px;
    }
    
    /* Floating book particles */
    .hero-3d .book-particle {
        position: absolute;
        font-size: 1.6rem;
        opacity: 0.55;
        pointer-events: none;
        z-index: 1;
    }
    
    .hero-3d .bp1 { top: 12%; left: 4%;  animation: float-left 4.5s ease-in-out infinite; }
    .hero-3d .bp2 { top: 55%; left: 8%;  animation: bounce-book 3.8s ease-in-out infinite 0.3s; font-size: 1.3rem; }
    .hero-3d .bp3 { top: 18%; right: 6%; animation: float-right 5.2s ease-in-out infinite; }
    .hero-3d .bp4 { top: 60%; right: 10%; animation: float 4.2s ease-in-out infinite 0.6s; font-size: 1.4rem; }
    .hero-3d .bp5 { top: 8%; left: 22%;  animation: sparkle 3s ease-in-out infinite; font-size: 1.1rem; }
    .hero-3d .bp6 { bottom: 10%; left: 18%; animation: float-slow 5.5s ease-in-out infinite 0.4s; font-size: 1.2rem; }
    .hero-3d .bp7 { top: 35%; right: 18%; animation: bounce-book 4.5s ease-in-out infinite 0.8s; font-size: 1.25rem; }
    .hero-3d .bp8 { bottom: 15%; right: 22%; animation: float-left 6s ease-in-out infinite 0.2s; font-size: 1.15rem; }
    
    /* Exchange scene in the middle-right */
    .exchange-scene {
        position: absolute;
        right: 28px;
        top: 50%;
        transform: translateY(-50%);
        display: flex;
        align-items: center;
        gap: 6px;
        z-index: 2;
        background: rgba(255,255,255,0.12);
        backdrop-filter: blur(6px);
        padding: 10px 16px;
        border-radius: 50px;
        border: 1px solid rgba(255,255,255,0.25);
    }
    
    .exchange-scene .student {
        font-size: 1.8rem;
        animation: float 3.5s ease-in-out infinite;
    }
    
    .exchange-scene .book-icon {
        font-size: 1.5rem;
        animation: bounce-book 2.8s ease-in-out infinite;
    }
    
    .exchange-scene .arrow {
        font-size: 1.3rem;
        color: #F9E79F;
        animation: exchange-arrow 1.8s ease-in-out infinite;
        font-weight: bold;
    }
    
    .hero-title {
        color: white !important;
        font-size: 2.45rem !important;
        font-weight: 700 !important;
        margin-bottom: 0.25rem !important;
        text-shadow: 0 4px 18px rgba(0,0,0,0.35);
        letter-spacing: -0.5px;
        position: relative;
        z-index: 3;
    }
    
    .hero-subtitle {
        color: rgba(255,255,255,0.95);
        font-size: 1.1rem;
        font-weight: 400;
        margin-bottom: 0.15rem;
        position: relative;
        z-index: 3;
    }
    
    .hero-college {
        color: #F9E79F;
        font-size: 1.65rem;
        font-weight: 700;
        margin-top: 0.3rem;
        text-shadow: 0 2px 10px rgba(0,0,0,0.25);
        position: relative;
        z-index: 3;
    }
    
    .hero-location {
        color: rgba(255,255,255,0.88);
        font-size: 0.92rem;
        margin-top: 4px;
        position: relative;
        z-index: 3;
    }

    /* ========== Sidebar – matching colourful front-end ========== */
    [data-testid="stSidebar"] {
        background: linear-gradient(175deg, 
            #0d4a2a 0%, 
            #145A32 25%, 
            #1a7a45 55%, 
            #27ae60 85%, 
            #2d8f4e 100%) !important;
        border-right: none !important;
        box-shadow: 4px 0 24px rgba(13, 74, 42, 0.35);
    }
    
    [data-testid="stSidebar"] > div:first-child {
        background: transparent !important;
        padding-top: 1.2rem;
    }
    
    /* Sidebar headers & text */
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span {
        color: #ffffff !important;
    }
    
    [data-testid="stSidebar"] h2 {
        font-size: 1.35rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.3px;
        text-shadow: 0 2px 8px rgba(0,0,0,0.25);
        margin-bottom: 0.6rem !important;
    }
    
    [data-testid="stSidebar"] h3 {
        font-size: 1.1rem !important;
        color: #F9E79F !important;
        text-shadow: 0 1px 4px rgba(0,0,0,0.2);
    }
    
    /* Radio / navigation items */
    [data-testid="stSidebar"] .stRadio > label {
        font-weight: 500;
        color: rgba(255,255,255,0.92) !important;
    }
    
    [data-testid="stSidebar"] [role="radiogroup"] label {
        background: rgba(255,255,255,0.08) !important;
        border-radius: 12px !important;
        padding: 0.55rem 0.9rem !important;
        margin-bottom: 0.35rem !important;
        border: 1px solid rgba(255,255,255,0.12) !important;
        transition: all 0.25s ease !important;
    }
    
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: rgba(255,255,255,0.18) !important;
        border-color: rgba(249, 231, 159, 0.45) !important;
        transform: translateX(4px);
    }
    
    /* Selected radio */
    [data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"],
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(135deg, rgba(249,231,159,0.25), rgba(255,255,255,0.15)) !important;
        border-color: #F9E79F !important;
        box-shadow: 0 4px 14px rgba(0,0,0,0.2);
    }
    
    /* Expander in sidebar */
    [data-testid="stSidebar"] [data-testid="stExpander"] {
        background: rgba(255,255,255,0.1) !important;
        border-radius: 14px !important;
        border: 1px solid rgba(255,255,255,0.18) !important;
        overflow: hidden;
    }
    
    [data-testid="stSidebar"] [data-testid="stExpander"] summary,
    [data-testid="stSidebar"] [data-testid="stExpander"] p,
    [data-testid="stSidebar"] [data-testid="stExpander"] li,
    [data-testid="stSidebar"] [data-testid="stExpander"] strong {
        color: #ffffff !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stExpander"] summary {
        font-weight: 600 !important;
        color: #F9E79F !important;
    }
    
    [data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.22) !important;
        margin: 1rem 0 !important;
    }
    
    /* Sidebar scrollbar */
    [data-testid="stSidebar"] ::-webkit-scrollbar {
        width: 6px;
    }
    [data-testid="stSidebar"] ::-webkit-scrollbar-track {
        background: rgba(0,0,0,0.15);
    }
    [data-testid="stSidebar"] ::-webkit-scrollbar-thumb {
        background: rgba(249,231,159,0.45);
        border-radius: 10px;
    }

    /* ========== Buttons ========== */
    .stButton > button {
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        border: none !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 18px rgba(20, 90, 50, 0.25);
    }
    
    /* Primary action buttons */
    div[data-testid="stForm"] button[kind="primary"],
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #145A32, #27AE60) !important;
        color: white !important;
    }

    /* ========== Price badge ========== */
    .price-badge {
        display: inline-block;
        background: linear-gradient(135deg, #145A32, #1E8449);
        color: white;
        padding: 0.35rem 0.9rem;
        border-radius: 50px;
        font-weight: 700;
        font-size: 1.05rem;
        box-shadow: 0 4px 12px rgba(20, 90, 50, 0.3);
        animation: pulse-glow 3s infinite;
    }

    /* ========== Condition chips ========== */
    .cond-chip {
        display: inline-block;
        padding: 0.2rem 0.7rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .cond-new { background: #D5F5E3; color: #145A32; }
    .cond-good { background: #FCF3CF; color: #7D6608; }
    .cond-fair { background: #FADBD8; color: #922B21; }

    /* ========== Image preview frame ========== */
    .book-img-frame {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 8px 20px rgba(0,0,0,0.12);
        border: 3px solid rgba(255,255,255,0.8);
        transition: transform 0.4s ease;
    }
    .book-img-frame:hover {
        transform: scale(1.04) rotate(1deg);
    }

    /* ========== Section headers – matching front-end ========== */
    .section-header {
        background: linear-gradient(90deg, 
            rgba(20,90,50,0.18) 0%, 
            rgba(39,174,96,0.08) 60%, 
            transparent 100%);
        padding: 0.75rem 1.2rem;
        border-left: 6px solid #145A32;
        border-radius: 0 16px 16px 0;
        margin-bottom: 1.3rem;
        box-shadow: 0 4px 14px rgba(20,90,50,0.08);
    }
    
    .section-header h2, .section-header h3 {
        color: #0d4a2a !important;
        text-shadow: 0 1px 2px rgba(255,255,255,0.6);
    }

    /* ========== Footer ========== */
    .custom-footer {
        text-align: center;
        color: #145A32;
        font-size: 0.9rem;
        font-weight: 500;
        padding: 1.5rem 0 0.5rem;
        margin-top: 2rem;
        border-top: 2px solid rgba(20,90,50,0.18);
        background: linear-gradient(90deg, transparent, rgba(20,90,50,0.06), transparent);
    }

    /* Hide Streamlit branding slightly */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Form containers – richer glass style */
    [data-testid="stForm"] {
        background: linear-gradient(145deg, 
            rgba(255,255,255,0.78) 0%, 
            rgba(240,250,240,0.72) 100%);
        backdrop-filter: blur(14px);
        border-radius: 20px;
        padding: 1.6rem;
        border: 1px solid rgba(20,90,50,0.18);
        box-shadow: 
            0 10px 32px rgba(20,90,50,0.1),
            inset 0 1px 0 rgba(255,255,255,0.7);
    }
    
    /* Input fields polish */
    [data-testid="stForm"] input,
    [data-testid="stForm"] textarea,
    [data-testid="stForm"] [data-baseweb="select"] {
        border-radius: 10px !important;
    }
    
    /* Info / success / warning boxes */
    [data-testid="stAlert"] {
        border-radius: 14px !important;
        border-left-width: 5px !important;
    }
    
    /* Chat messages */
    [data-testid="stChatMessage"] {
        border-radius: 16px !important;
        background: rgba(255,255,255,0.7) !important;
        backdrop-filter: blur(8px);
        border: 1px solid rgba(20,90,50,0.1);
        margin-bottom: 0.6rem;
    }
    
    /* Metric / caption polish */
    .stCaption, [data-testid="stCaption"] {
        color: #1a5c35 !important;
    }
    
    /* Divider */
    hr {
        border-color: rgba(20,90,50,0.18) !important;
    }
    
    /* Selectbox / text input in main area */
    .stSelectbox > div > div,
    .stTextInput > div > div > input {
        border-radius: 10px !important;
        border-color: rgba(20,90,50,0.25) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Direct Google Sheets Connection Setup ---
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

wb_districts = [
    "Alipurduar",
    "Arambagh",
    "Bankura",
    "Basirhat",
    "Birbhum",
    "Cooch Behar",
    "Dakshin Dinajpur",
    "Darjeeling",
    "Hooghly",
    "Howrah",
    "Jalpaiguri",
    "Jangipur",
    "Jhargram",
    "Kalimpong",
    "Kolkata",
    "Malda",
    "Murshidabad",
    "Nadia",
    "North 24 Parganas",
    "Paschim Bardhaman",
    "Paschim Medinipur",
    "Purba Bardhaman",
    "Purba Medinipur",
    "Purulia",
    "South 24 Parganas",
    "Sundarban",
    "Uttar Dinajpur",
]

departments_list = sorted([
    "Physics",
    "Mathematics",
    "Chemistry",
    "Computer Science",
    "Zoology",
    "Botany",
    "Anthropology",
    "Food & Nutrition",
    "Electronics",
    "Bengali",
    "English",
    "History",
    "Geography",
    "Philosophy",
    "Physical Education",
    "Sanskrit",
    "Education",
    "Sociology",
    "Psychology",
    "Microbiology",
    "Biotechnology / Biochemistry",
    "Environmental Science",
    "Statistics",
    "Geology",
    "Journalism & Mass Communication",
    "Library & Information Science",
    "Urdu",
    "Hindi",
    "Arabic",
    "Law / B.A. LL.B.",
    "Business Administration (BBA)",
    "Commerce / Accountancy",
    "General / Other",
])

semesters_list = [
    "1st Semester",
    "2nd Semester",
    "3rd Semester",
    "4th Semester",
    "5th Semester",
    "6th Semester",
    "7th Semester",
    "8th Semester",
]


def contains_profanity(text):
  banned_words = [
      "sex",
      "porn",
      "xxx",
      "adult",
      "nude",
      "erotic",
      "gangbang",
      "rape",
      "slut",
      "whore",
      "fuck",
      "shit",
      "bitch",
  ]
  text_lower = text.lower()
  for word in banned_words:
    if word in text_lower:
      return True
  return False


def process_book_image(uploaded_file):
  """Resize image and convert to base64 string for storage."""
  if uploaded_file is None:
    return ""
  try:
    img = Image.open(uploaded_file)
    # Convert to RGB if necessary (handles PNG with alpha)
    if img.mode in ("RGBA", "P"):
      img = img.convert("RGB")
    # Resize keeping aspect ratio (max side 320px)
    max_side = 320
    img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=78, optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    return b64
  except Exception:
    return ""


def get_gspread_client():
  creds_dict = dict(st.secrets["connections"]["gsheets"])
  creds_dict.pop("spreadsheet", None)
  creds_dict.pop("type", None)

  creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
  client = gspread.authorize(creds)
  return client


def load_data():
  client = get_gspread_client()
  spreadsheet_url = "https://docs.google.com/spreadsheets/d/1nOYLY09PtuhZYuAEKED8Y5jSKTz1e4Bulh4mWtEsJbY/edit?gid=0#gid=0"
  sheet = client.open_by_url(spreadsheet_url).worksheet("Sheet1")
  data = sheet.get_all_records()
  df = pd.DataFrame(data)
  if "Price (₹)" in df.columns:
    df["Price (₹)"] = (
        pd.to_numeric(df["Price (₹)"], errors="coerce").fillna(0).astype(int)
    )
  if "PIN" in df.columns:
    df["PIN"] = df["PIN"].astype(str).fillna("")
  if "Secret Word" in df.columns:
    df["Secret Word"] = df["Secret Word"].astype(str).fillna("")
  if "Book Image" not in df.columns:
    df["Book Image"] = ""
  else:
    df["Book Image"] = df["Book Image"].astype(str).fillna("")
  return df


def update_data(df):
  client = get_gspread_client()
  spreadsheet_url = "https://docs.google.com/spreadsheets/d/1nOYLY09PtuhZYuAEKED8Y5jSKTz1e4Bulh4mWtEsJbY/edit?gid=0#gid=0"
  sheet = client.open_by_url(spreadsheet_url).worksheet("Sheet1")
  # Clean NaN values to prevent JSON compliance errors
  df = df.fillna("")
  # Ensure Book Image column exists
  if "Book Image" not in df.columns:
    df["Book Image"] = ""
  sheet.update([df.columns.values.tolist()] + df.values.tolist(), "A1")


def load_reviews_data():
  try:
    client = get_gspread_client()
    spreadsheet_url = "https://docs.google.com/spreadsheets/d/1nOYLY09PtuhZYuAEKED8Y5jSKTz1e4Bulh4mWtEsJbY/edit?gid=0#gid=0"
    sheet = client.open_by_url(spreadsheet_url).worksheet("Reviews")
    data = sheet.get_all_records()
    return pd.DataFrame(data)
  except Exception:
    return pd.DataFrame(
        columns=[
            "Timestamp",
            "Name",
            "Department",
            "Rating",
            "Review / Suggestion",
        ]
    )


def append_review_data(new_row_df):
  client = get_gspread_client()
  spreadsheet_url = "https://docs.google.com/spreadsheets/d/1nOYLY09PtuhZYuAEKED8Y5jSKTz1e4Bulh4mWtEsJbY/edit?gid=0#gid=0"
  sheet = client.open_by_url(spreadsheet_url).worksheet("Reviews")
  existing_data = load_reviews_data()
  combined_df = pd.concat([existing_data, new_row_df], ignore_index=True).fillna(
      ""
  )
  sheet.update(
      [combined_df.columns.values.tolist()] + combined_df.values.tolist(), "A1"
  )


if "books_db" not in st.session_state:
  try:
    st.session_state.books_db = load_data()
  except Exception as e:
    st.session_state.books_db = pd.DataFrame()
    st.error(f"Error loading initial data: {e}")

# --- Header Section with Logo + 3D Hero ---
col_logo, col_title = st.columns([1, 5])

with col_logo:
  try:
    st.image("logo_pjc.png", width=110)
  except Exception:
    st.markdown(
        """
        <div class="float-anim" style="font-size: 70px; text-align: center;">
          📚
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_title:
  st.markdown(
      """
      <div class="hero-3d">
        <!-- Floating colourful book particles -->
        <span class="book-particle bp1">📚</span>
        <span class="book-particle bp2">📖</span>
        <span class="book-particle bp3">📗</span>
        <span class="book-particle bp4">📘</span>
        <span class="book-particle bp5">✨</span>
        <span class="book-particle bp6">📙</span>
        <span class="book-particle bp7">📕</span>
        <span class="book-particle bp8">📓</span>
        
        <!-- Animated exchange scene (students passing books) -->
        <div class="exchange-scene">
          <span class="student">👩‍🎓</span>
          <span class="book-icon">📕</span>
          <span class="arrow">⇄</span>
          <span class="book-icon">📗</span>
          <span class="student">👨‍🎓</span>
        </div>
        
        <div class="hero-title">Textbook Exchange Platform</div>
        <div class="hero-subtitle">Maintained by</div>
        <div class="hero-college">Prabhu Jagatbandhu College</div>
        <div class="hero-location">
          Andul-Mouri, Howrah • Pin-711302 &nbsp;|&nbsp; Campus Textbook Exchange Programme
        </div>
      </div>
      """,
      unsafe_allow_html=True,
  )

st.markdown(
    """
    <div style="background: linear-gradient(135deg, rgba(20,90,50,0.12), rgba(39,174,96,0.08)); 
                backdrop-filter: blur(10px); 
                border-radius: 16px; padding: 1.1rem 1.5rem; margin-bottom: 1rem;
                border: 1px solid rgba(20,90,50,0.2); text-align: center;
                box-shadow: 0 6px 20px rgba(20,90,50,0.08);">
      <span style="font-size: 1.05rem; color: #0d4a2a; font-weight: 500;">
        Welcome to the official peer-to-peer textbook & reference book marketplace for students.
        Pass down your old books to juniors at affordable prices and buy what you need directly from your seniors!
      </span>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """<p style="color: #145A32; font-size: 13px; text-align: center; margin-top: 8px; font-weight: 500;">© Dr. Kisor Mukhopadhyay, Prabhu Jagatbandhu College. All rights reserved.</p>""",
    unsafe_allow_html=True,
)
st.divider()

# --- Sidebar Sequential Radio Navigation & User Guide ---
st.sidebar.header("Navigation")
menu = st.sidebar.radio(
    "Go to",
    [
        "About the Programme",
        "Browse available books",
        "List a book for sale",
        "App reviews and suggestions",
        "FAQ Chatbot",
    ],
)

st.sidebar.markdown("---")
st.sidebar.subheader("📖 Quick User Guide")

with st.sidebar.expander("How to Use This App", expanded=False):
  st.markdown("""
    **1. Browse Available Books**
    * Go to **Browse available books** from the main menu.
    * Use filters (Department, Semester) or search by title/author.
    * Click **📱 WhatsApp QR** to scan and chat with the seller instantly.
    * See book photos when sellers have uploaded them!
    
    **2. List Your Old Book**
    * Select **List a book for sale**.
    * Fill out the book details, price, and your contact info.
    * **Upload a clear photo** of your book (optional but highly recommended).
    * *Important:* Set a **4-digit PIN** and a **Secret Recovery Word** so you can manage or edit your listing later.
    
    **3. Edit or Mark as Sold**
    * Under **Browse available books**, click **Mark as Sold** or **Edit Listing** on your post.
    * Enter your 4-digit PIN to confirm.
    * Forgot your PIN? Click **🔄 Forgot PIN?** and use your Secret Recovery Word to generate a new one.
    
    **4. Ask the Assistant**
    * Head over to the **FAQ Chatbot** tab if you have questions about available stock or app features!
    """)

# ==========================================
# 1. BROWSE, EDIT & MARK AS SOLD SECTION
# ==========================================
if menu == "Browse available books":
  st.markdown(
      '<div class="section-header"><h2 style="margin:0; color:#145A32;">📖 Browse Available Text / Reference Books</h2></div>',
      unsafe_allow_html=True,
  )

  try:
    st.session_state.books_db = load_data()
  except Exception:
    pass

  df = st.session_state.books_db

  if df is None or df.empty or "Status" not in df.columns:
    st.info("No books are currently listed.")
  else:
    available_df = df[df["Status"].astype(str).str.lower() == "available"]

    if available_df.empty:
      st.info(
          "No active books available right now. Check back later or list your"
          " old book!"
      )
    else:
      col1, col2, col3 = st.columns(3)

      with col1:
        search_query = st.text_input(
            "🔍 Search by Title, Author, or Institution", ""
        ).lower()
      with col2:
        departments = ["All"] + sorted(
            available_df["Department"].dropna().unique().tolist()
        )
        selected_dept = st.selectbox("Filter by Department", departments)
      with col3:
        semesters = ["All"] + sorted(
            available_df["Semester"].dropna().unique().tolist()
        )
        selected_sem = st.selectbox("Filter by Semester", semesters)

      filtered_df = available_df.copy()

      if search_query:
        filtered_df = filtered_df[
            filtered_df["Title"].astype(str).str.lower().str.contains(
                search_query, na=False
            )
            | filtered_df["Author"]
            .astype(str)
            .str.lower()
            .str.contains(search_query, na=False)
            | filtered_df["Institution"]
            .astype(str)
            .str.lower()
            .str.contains(search_query, na=False)
        ]
      if selected_dept != "All":
        filtered_df = filtered_df[filtered_df["Department"] == selected_dept]
      if selected_sem != "All":
        filtered_df = filtered_df[filtered_df["Semester"] == selected_sem]

      st.markdown(
          f"""
          <div style="background: linear-gradient(90deg, #145A32, #27AE60); 
                      color: white; padding: 0.6rem 1.2rem; border-radius: 12px; 
                      display: inline-block; margin: 0.8rem 0 1.2rem; font-weight: 600;">
            Showing {len(filtered_df)} available book(s)
          </div>
          """,
          unsafe_allow_html=True,
      )

      for index, row in filtered_df.iterrows():
        with st.container():
          # Use columns: image | details | actions
          has_image = (
              "Book Image" in row
              and isinstance(row["Book Image"], str)
              and len(str(row["Book Image"]).strip()) > 50
          )

          if has_image:
            col_img, col_a, col_b, col_c = st.columns([1.1, 2.2, 1.2, 1.1])
          else:
            col_img = None
            col_a, col_b, col_c = st.columns([2.5, 1.2, 1.1])

          if has_image and col_img is not None:
            with col_img:
              try:
                img_bytes = base64.b64decode(row["Book Image"])
                st.markdown('<div class="book-img-frame">', unsafe_allow_html=True)
                st.image(img_bytes, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
              except Exception:
                st.markdown(
                    '<div style="height:140px; background:#e8f5e9; border-radius:12px; display:flex; align-items:center; justify-content:center; font-size:40px;">📚</div>',
                    unsafe_allow_html=True,
                )

          with col_a:
            st.markdown(
                f"#### {row['Title']}  \n<em style='color:#555; font-size:0.95rem;'>{row['Author']}</em>",
                unsafe_allow_html=True,
            )
            st.caption(
                f"**Department:** {row['Department']} | **Semester:**"
                f" {row['Semester']}"
            )
            # Condition chip
            cond = str(row.get("Condition", "")).strip()
            if "Like New" in cond:
              chip_class = "cond-new"
            elif "Good" in cond:
              chip_class = "cond-good"
            else:
              chip_class = "cond-fair"
            st.markdown(
                f'<span class="cond-chip {chip_class}">{cond}</span>',
                unsafe_allow_html=True,
            )

            district_val = (
                row.get("District", "") if "District" in row else ""
            )
            inst_val = row.get("Institution", "") if "Institution" in row else ""
            if district_val or inst_val:
              st.caption(
                  f"📍 **District:** {district_val} | **Institution:**"
                  f" {inst_val}"
              )
            st.markdown(
                f'<div style="margin-top:8px;"><span class="price-badge">₹{row["Price (₹)"]}</span></div>',
                unsafe_allow_html=True,
            )

          with col_b:
            st.markdown(f"**Seller:** {row['Seller Name']}")
            st.info(f"📱 Contact:\n`{row['Contact (WhatsApp/Email)']}`")

          with col_c:
            st.markdown("### ")
            contact_info = str(row["Contact (WhatsApp/Email)"]).strip()

            parts = [p.strip() for p in contact_info.split(",")]
            phone_part = ""
            for part in parts:
              cleaned_digits = re.sub(r"\D", "", part)
              if len(cleaned_digits) >= 10:
                phone_part = cleaned_digits
                break

            if phone_part:
              clean_num = phone_part
              wa_num = "91" + clean_num if len(clean_num) == 10 else clean_num
              wa_text = f"Hi {row['Seller Name']}, I am interested in your textbook '{row['Title']}' listed on PJC Textbook Exchange."
              wa_url = (
                  f"https://wa.me/{wa_num}?text={wa_text.replace(' ', '%20')}"
              )

              if st.button(
                  "📱 WhatsApp QR", key=f"qr_btn_{index}", use_container_width=True
              ):
                st.session_state[f"show_qr_{index}"] = not st.session_state.get(
                    f"show_qr_{index}", False
                )

              if st.session_state.get(f"show_qr_{index}", False):
                st.markdown(
                    """
                            <div style="background-color: rgba(220, 225, 235, 0.65); padding: 8px; border-radius: 8px; border: 1px solid rgba(200, 205, 215, 0.8); text-align: center; margin-top: 5px; margin-bottom: 5px;">
                                <p style="margin: 0; font-size: 11px; color: #145A32; font-weight: bold;">SCAN TO CHAT</p>
                            </div>
                            """,
                    unsafe_allow_html=True,
                )
                img = qrcode.make(wa_url)
                buf = BytesIO()
                img.save(buf, format="PNG")
                st.image(buf.getvalue(), width=130, caption="Scan with phone")

            # --- EDIT LISTING BUTTON & LOGIC ---
            if st.button(
                "✏️ Edit Listing", key=f"edit_btn_{index}", use_container_width=True
            ):
              current_edit_state = st.session_state.get(
                  f"show_edit_box_{index}", False
              )
              st.session_state[f"show_edit_box_{index}"] = not current_edit_state
              st.session_state[f"show_pin_box_{index}"] = False
              st.session_state[f"show_forgot_box_{index}"] = False
              st.session_state[f"authorized_edit_{index}"] = False
              st.rerun()

            if st.session_state.get(f"show_edit_box_{index}", False):
              edit_pin = st.text_input(
                  "Enter PIN to Edit:",
                  type="password",
                  max_chars=4,
                  key=f"edit_pin_input_{index}",
              )
              if st.button("Verify & Edit", key=f"verify_edit_{index}"):
                saved_pin = str(row.get("PIN", "")).strip()
                if saved_pin and str(edit_pin).strip() == saved_pin:
                  st.session_state[f"authorized_edit_{index}"] = True
                  st.rerun()
                else:
                  st.error("Incorrect PIN!")

              if st.button("🔄 Forgot PIN?", key=f"forgot_edit_btn_{index}"):
                st.session_state[f"show_forgot_box_{index}"] = (
                    not st.session_state.get(
                        f"show_forgot_box_{index}", False
                    )
                )
                st.rerun()

            # --- MARK AS SOLD BUTTON & LOGIC ---
            if st.button(
                "🏷️ Mark as Sold", key=f"sold_{index}", use_container_width=True
            ):
              current_sold_state = st.session_state.get(
                  f"show_pin_box_{index}", False
              )
              st.session_state[f"show_pin_box_{index}"] = not current_sold_state
              st.session_state[f"show_edit_box_{index}"] = False
              st.session_state[f"show_forgot_box_{index}"] = False
              st.session_state[f"authorized_edit_{index}"] = False
              st.rerun()

            if st.session_state.get(f"show_pin_box_{index}", False):
              entered_pin = st.text_input(
                  "Enter Seller PIN:",
                  type="password",
                  max_chars=4,
                  key=f"pin_input_{index}",
              )
              if st.button("Confirm Sold", key=f"confirm_sold_{index}"):
                saved_pin = str(row.get("PIN", "")).strip()
                if saved_pin and str(entered_pin).strip() == saved_pin:
                  try:
                    full_df = load_data()
                    full_df.at[index, "Status"] = "Sold"
                    full_df["Price (₹)"] = (
                        pd.to_numeric(full_df["Price (₹)"], errors="coerce")
                        .fillna(0)
                        .astype(int)
                    )
                    full_df["PIN"] = full_df["PIN"].astype(str).fillna("")
                    full_df["Secret Word"] = (
                        full_df["Secret Word"].astype(str).fillna("")
                    )
                    if "Book Image" not in full_df.columns:
                      full_df["Book Image"] = ""
                    update_data(full_df)
                    st.session_state.books_db = full_df
                    st.session_state[f"show_pin_box_{index}"] = False
                    st.success("Book successfully marked as sold!")
                    st.rerun()
                  except Exception as e:
                    st.error(f"Error updating status: {e}")
                else:
                  st.error("Incorrect PIN! Action denied.")

              if st.button("🔄 Forgot PIN?", key=f"forgot_sold_btn_{index}"):
                st.session_state[f"show_forgot_box_{index}"] = (
                    not st.session_state.get(
                        f"show_forgot_box_{index}", False
                    )
                )
                st.rerun()

            # --- SHARED SECRET RECOVERY BOX ---
            if st.session_state.get(f"show_forgot_box_{index}", False):
              st.markdown("---")
              secret_input = st.text_input(
                  "Enter your Secret Recovery Word:",
                  type="password",
                  key=f"secret_input_{index}",
                  placeholder="Set when you listed the book",
              )
              if st.button("Regenerate New PIN", key=f"do_reset_{index}"):
                actual_secret = str(row.get("Secret Word", "")).strip().lower()
                if (
                    secret_input.strip()
                    and secret_input.strip().lower() == actual_secret
                ):
                  new_random_pin = f"{random.randint(1000, 9999)}"
                  try:
                    full_df = load_data()
                    full_df.at[index, "PIN"] = str(new_random_pin)
                    full_df["Price (₹)"] = (
                        pd.to_numeric(full_df["Price (₹)"], errors="coerce")
                        .fillna(0)
                        .astype(int)
                    )
                    full_df["PIN"] = full_df["PIN"].astype(str).fillna("")
                    full_df["Secret Word"] = (
                        full_df["Secret Word"].astype(str).fillna("")
                    )
                    if "Book Image" not in full_df.columns:
                      full_df["Book Image"] = ""
                    update_data(full_df)
                    st.session_state.books_db = full_df
                    st.success(
                        f"✅ Verified! Your new 4-digit PIN is:"
                        f" **{new_random_pin}**. Please save it securely!"
                    )
                    st.session_state[f"show_forgot_box_{index}"] = False
                  except Exception as e:
                    st.error(f"Error resetting PIN: {e}")
                else:
                  st.error("❌ Incorrect Secret Recovery Word! Access denied.")

          # --- FULL-WIDTH EDIT FORM ---
          if st.session_state.get(f"authorized_edit_{index}", False):
            st.markdown("---")
            with st.form(key=f"update_form_{index}"):
              st.markdown("### 📝 Edit Listing Details")
              form_col1, form_col2 = st.columns(2)

              with form_col1:
                new_title = st.text_input("Book Title", value=row["Title"])
                new_author = st.text_input(
                    "Author / Publisher", value=row["Author"]
                )

                curr_dept = (
                    row["Department"]
                    if row["Department"] in departments_list
                    else departments_list[0]
                )
                new_dept = st.selectbox(
                    "Department / Stream",
                    departments_list,
                    index=departments_list.index(curr_dept),
                )

                curr_sem = (
                    row["Semester"]
                    if row["Semester"] in semesters_list
                    else semesters_list[0]
                )
                new_sem = st.selectbox(
                    "Target Semester",
                    semesters_list,
                    index=semesters_list.index(curr_sem),
                )

                curr_dist = (
                    row["District"]
                    if "District" in row and row["District"] in wb_districts
                    else wb_districts[0]
                )
                new_dist = st.selectbox(
                    "District",
                    wb_districts,
                    index=wb_districts.index(curr_dist),
                )

              with form_col2:
                new_price = st.number_input(
                    "Expected Price (₹)",
                    min_value=0,
                    value=int(row["Price (₹)"])
                    if pd.notna(row["Price (₹)"])
                    else 100,
                )

                cond_options = ["Like New", "Good", "Fair / Heavily Used"]
                curr_cond = (
                    row["Condition"]
                    if row["Condition"] in cond_options
                    else cond_options[0]
                )
                new_cond = st.selectbox(
                    "Book Condition",
                    cond_options,
                    index=cond_options.index(curr_cond),
                )

                new_seller_name = st.text_input(
                    "Your Full Name", value=row["Seller Name"]
                )
                new_contact = st.text_input(
                    "Your WhatsApp Number or Email",
                    value=row["Contact (WhatsApp/Email)"],
                )
                new_inst = st.text_input(
                    "Institution / Other",
                    value=row.get("Institution", ""),
                )
                new_pin = st.text_input(
                    "Update 4-digit PIN",
                    value=str(row.get("PIN", "")),
                    type="password",
                    max_chars=4,
                )
                new_secret = st.text_input(
                    "Update Secret Recovery Word",
                    value=str(row.get("Secret Word", "")),
                    type="password",
                )

              # Image update option
              st.markdown("**Update Book Photo** (optional)")
              new_image_file = st.file_uploader(
                  "Upload a new photo of the book",
                  type=["jpg", "jpeg", "png", "webp"],
                  key=f"edit_img_{index}",
              )
              keep_old_img = st.checkbox(
                  "Keep existing photo (if any)",
                  value=True,
                  key=f"keep_img_{index}",
              )

              update_submitted = st.form_submit_button(
                  "💾 Save All Changes", use_container_width=True
              )
              if update_submitted:
                try:
                  full_df = load_data()
                  full_df.at[index, "Title"] = new_title
                  full_df.at[index, "Author"] = new_author
                  full_df.at[index, "Department"] = new_dept
                  full_df.at[index, "Semester"] = new_sem
                  full_df.at[index, "District"] = new_dist
                  full_df.at[index, "Institution"] = new_inst
                  full_df.at[index, "Price (₹)"] = int(new_price)
                  full_df.at[index, "Condition"] = new_cond
                  full_df.at[index, "Seller Name"] = new_seller_name
                  full_df.at[index, "Contact (WhatsApp/Email)"] = new_contact

                  if new_pin.strip():
                    full_df.at[index, "PIN"] = str(new_pin).strip()
                  if new_secret.strip():
                    full_df.at[index, "Secret Word"] = (
                        str(new_secret).strip().lower()
                    )

                  # Handle image
                  if "Book Image" not in full_df.columns:
                    full_df["Book Image"] = ""
                  if new_image_file is not None:
                    full_df.at[index, "Book Image"] = process_book_image(
                        new_image_file
                    )
                  elif not keep_old_img:
                    full_df.at[index, "Book Image"] = ""

                  full_df["Price (₹)"] = (
                      pd.to_numeric(full_df["Price (₹)"], errors="coerce")
                      .fillna(0)
                      .astype(int)
                  )
                  full_df["PIN"] = full_df["PIN"].astype(str).fillna("")
                  full_df["Secret Word"] = (
                      full_df["Secret Word"].astype(str).fillna("")
                  )
                  full_df["Book Image"] = full_df["Book Image"].astype(str).fillna("")

                  update_data(full_df)
                  st.session_state.books_db = full_df
                  st.success("Listing fully updated successfully!")
                  st.session_state[f"authorized_edit_{index}"] = False
                  st.session_state[f"show_edit_box_{index}"] = False
                  st.rerun()
                except Exception as e:
                  st.error(f"Error updating listing: {e}")

          st.divider()

# ==========================================
# 2. LIST A BOOK SECTION
# ==========================================
elif menu == "List a book for sale":
  st.markdown(
      '<div class="section-header"><h2 style="margin:0; color:#145A32;">📝 Sell Your Old Textbooks / Reference Books</h2></div>',
      unsafe_allow_html=True,
  )

  st.markdown(
      """
      <div style="background: rgba(39,174,96,0.12); border-left: 4px solid #27AE60; 
                  padding: 0.8rem 1.2rem; border-radius: 0 12px 12px 0; margin-bottom: 1.2rem;">
        <strong>💡 Tip:</strong> Upload a clear photo of your book — listings with photos get significantly more responses!
      </div>
      """,
      unsafe_allow_html=True,
  )

  with st.form("book_list_form"):
    col1, col2 = st.columns(2)

    with col1:
      title = st.text_input("Book Title*")
      author = st.text_input("Author / Publisher*")
      department = st.selectbox("Department / Stream*", departments_list)
      semester = st.selectbox("Target Semester*", semesters_list)
      district = st.selectbox("Select District*", options=wb_districts)
      seller_pin = st.text_input(
          "Set a 4-digit PIN to close/edit this listing*",
          type="password",
          max_chars=4,
          placeholder="e.g. 1234",
      )

    with col2:
      price = st.number_input(
          "Expected Price (₹)*", min_value=0, step=10, value=100
      )
      condition = st.selectbox(
          "Book Condition*", ["Like New", "Good", "Fair / Heavily Used"]
      )
      seller_name = st.text_input("Your Full Name*")
      contact = st.text_input(
          "Your WhatsApp Number or Email*",
          placeholder="e.g., 9876543210 or email@domain.com",
      )
      institution = st.text_input(
          "Institution / Other*",
          placeholder="e.g., Prabhu Jagatbandhu College",
      )
      secret_word = st.text_input(
          "Set a Secret Recovery Word (for password reset)*",
          type="password",
          placeholder="e.g., your pet's name or secret phrase",
      )

    # Book image upload
    st.markdown("**📸 Book Photo** (highly recommended)")
    book_image = st.file_uploader(
        "Upload a clear photo of the book cover / pages",
        type=["jpg", "jpeg", "png", "webp"],
        help="Images are automatically resized & compressed for fast loading.",
    )

    submitted = st.form_submit_button("🚀 Post Listing", use_container_width=True)
    st.caption(
        "⚠️ Note: All listings are monitored. Uploading abusive, plagiarized,"
        " or inappropriate material will result in a permanent ban and reporting"
        " to college authorities."
    )

    if submitted:
      if (
          not title
          or not author
          or not seller_name
          or not contact
          or not institution
          or not seller_pin
          or not secret_word
      ):
        st.error(
            "Please fill in all required fields, including the PIN and Secret"
            " Recovery Word."
        )
      elif contains_profanity(title) or contains_profanity(author):
        st.error(
            "⚠️ Your submission contains prohibited or inappropriate language."
            " Please review and try again."
        )
      else:
        try:
          current_df = load_data()
          img_b64 = process_book_image(book_image) if book_image else ""

          new_entry = pd.DataFrame([
              {
                  "Status": "Available",
                  "Title": title,
                  "Author": author,
                  "Department": department,
                  "Semester": semester,
                  "District": district,
                  "Institution": institution,
                  "Price (₹)": int(price),
                  "Condition": condition,
                  "Seller Name": seller_name,
                  "Contact (WhatsApp/Email)": contact,
                  "Date Posted": datetime.now(ZoneInfo("Asia/Kolkata")).strftime(
                      "%Y-%m-%d"
                  ),
                  "PIN": str(seller_pin).strip(),
                  "Secret Word": str(secret_word).strip().lower(),
                  "Book Image": img_b64,
              }
          ])

          updated_df = pd.concat([current_df, new_entry], ignore_index=True)
          updated_df["Price (₹)"] = (
              pd.to_numeric(updated_df["Price (₹)"], errors="coerce")
              .fillna(0)
              .astype(int)
          )
          updated_df["PIN"] = updated_df["PIN"].astype(str).fillna("")
          updated_df["Secret Word"] = (
              updated_df["Secret Word"].astype(str).fillna("")
          )
          if "Book Image" not in updated_df.columns:
            updated_df["Book Image"] = ""
          updated_df["Book Image"] = updated_df["Book Image"].astype(str).fillna("")

          update_data(updated_df)
          st.session_state.books_db = updated_df

          st.success(
              "🎉 Success! Your book has been listed securely with your PIN and"
              " Secret Recovery Word."
              + (" Photo uploaded successfully!" if img_b64 else "")
          )
          st.balloons()
        except Exception as e:
          st.error(f"Failed to save listing: {e}")

# ==========================================
# 3. REVIEWS & FEEDBACK SECTION
# ==========================================
elif menu == "App reviews and suggestions":
  st.markdown(
      '<div class="section-header"><h2 style="margin:0; color:#145A32;">💬 App Reviews & Modification Suggestions</h2></div>',
      unsafe_allow_html=True,
  )
  st.write(
      "We'd love to hear your thoughts! Let us know how your experience has"
      " been or suggest new features you'd like to see added to this platform."
  )

  col_form, col_list = st.columns([1, 1.2], gap="large")

  with col_form:
    st.subheader("📝 Leave Your Feedback")
    with st.form("review_form"):
      rev_name = st.text_input("Your Name / Student ID*")
      rev_dept = st.selectbox("Your Department*", departments_list)
      rev_rating = st.selectbox(
          "Rating*",
          [
              "⭐⭐⭐⭐⭐ (5/5 - Excellent)",
              "⭐⭐⭐⭐ (4/5 - Very Good)",
              "⭐⭐⭐ (3/5 - Average)",
              "⭐⭐ (2/5 - Needs Improvement)",
              "⭐ (1/5 - Poor)",
          ],
      )
      rev_text = st.text_area(
          "Your Review or Suggested Modifications*",
          placeholder="Share what works well or what features should be added...",
      )

      review_submitted = st.form_submit_button("Submit Review", use_container_width=True)

      if review_submitted:
        if not rev_name.strip() or not rev_text.strip():
          st.error("Please fill in your name and review details.")
        elif contains_profanity(rev_text):
          st.error(
              "⚠️ Your feedback contains prohibited language. Please revise it."
          )
        else:
          try:
            ist_time = datetime.now(ZoneInfo("Asia/Kolkata")).strftime(
                "%Y-%m-%d %H:%M:%S"
            )
            new_review_df = pd.DataFrame([
                {
                    "Timestamp": ist_time,
                    "Name": rev_name.strip(),
                    "Department": rev_dept,
                    "Rating": rev_rating,
                    "Review / Suggestion": rev_text.strip(),
                }
            ])
            append_review_data(new_review_df)
            st.success(
                "🎉 Thank you! Your review and suggestions have been recorded."
            )
            st.balloons()
          except Exception as e:
            st.error(f"Failed to submit review: {e}")

  with col_list:
    st.subheader("⭐ Community Feedback & Suggestions")
    reviews_df = load_reviews_data()

    if reviews_df.empty:
      st.info("No reviews yet. Be the first to share your feedback!")
    else:
      for idx, r_row in reviews_df.iloc[::-1].iterrows():
        with st.container():
          st.markdown(
              f"""
              <div class="glass-card" style="padding: 1rem 1.2rem;">
                <strong>{r_row.get('Name', 'Anonymous')}</strong>
                <span style="color:#666; font-size:0.9rem;"> ({r_row.get('Department', 'General')}) — {r_row.get('Timestamp', '')}</span><br>
                <span style="font-size:1.1rem;">{r_row.get('Rating', '')}</span><br>
                <span style="color:#333;">💭 {r_row.get('Review / Suggestion', '')}</span>
              </div>
              """,
              unsafe_allow_html=True,
          )

# ==========================================
# 4. FAQ CHATBOT SECTION
# ==========================================
elif menu == "FAQ Chatbot":
  st.markdown(
      '<div class="section-header"><h2 style="margin:0; color:#145A32;">🤖 PJC Textbook / Reference Book Exchange Assistant</h2></div>',
      unsafe_allow_html=True,
  )
  st.write(
      "Have questions about how to use the platform or looking for a specific"
      " book? Ask our assistant below!"
  )

  if "chatbot_messages" not in st.session_state:
    st.session_state.chatbot_messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! I am your PJC Textbook Exchange guide. How can I help"
                " you today? You can ask me about listing books, finding"
                " textbooks, resetting PINs, uploading photos, or contacting sellers."
            ),
        }
    ]

  for message in st.session_state.chatbot_messages:
    with st.chat_message(message["role"]):
      st.markdown(message["content"])

  if user_query := st.chat_input(
      "Ask a question (e.g., 'How do I reset my PIN?')"
  ):
    st.session_state.chatbot_messages.append(
        {"role": "user", "content": user_query}
    )
    with st.chat_message("user"):
      st.markdown(user_query)

    query_lower = user_query.lower()
    bot_response = ""

    # --- DYNAMIC INVENTORY CHECK ---
    is_inventory_query = any(
        kw in query_lower
        for kw in [
            "available",
            "stock",
            "have",
            "list",
            "book for",
            "physics",
            "chemistry",
            "mathematics",
            "sem",
            "semester",
            "find",
            "search",
        ]
    )

    if is_inventory_query:
      try:
        live_df = load_data()
        available_books = live_df[
            live_df["Status"].astype(str).str.lower() == "available"
        ]

        matched_books = pd.DataFrame(columns=available_books.columns)
        stop_words = {
            "do",
            "you",
            "have",
            "any",
            "book",
            "books",
            "the",
            "a",
            "an",
            "is",
            "for",
        }
        keywords = [
            w for w in query_lower.split() if w not in stop_words and len(w) > 2
        ]

        if keywords:
          pattern = "|".join(keywords)
          matched_books = available_books[
              available_books["Title"]
              .astype(str)
              .str.lower()
              .str.contains(pattern, na=False)
              | available_books["Department"]
              .astype(str)
              .str.lower()
              .str.contains(pattern, na=False)
              | available_books["Author"]
              .astype(str)
              .str.lower()
              .str.contains(pattern, na=False)
          ]

        if matched_books.empty:
          bot_response = (
              "I checked our active inventory, but I couldn't find any books"
              " matching your request right now. You can check the **'Browse"
              " available books'** page to see all active listings!"
          )
        else:
          bot_response = (
              f"Yes! Here are **{len(matched_books)} matching book(s)**"
              " currently available in our inventory:\n\n"
          )
          for _, b_row in matched_books.head(5).iterrows():
            bot_response += f"- **{b_row['Title']}** by *{b_row['Author']}* ({b_row['Department']}, {b_row['Semester']}) — **₹{b_row['Price (₹)']}** [Contact: `{b_row['Contact (WhatsApp/Email)']}`]\n"
          if len(matched_books) > 5:
            bot_response += (
                "\n*(Showing top 5 matches. Visit 'Browse available books' to"
                " see more!)*"
            )
      except Exception:
        bot_response = (
            "I tried fetching the live inventory but encountered an error."
            " Please check the **'Browse available books'** section directly!"
        )

    # --- STANDARD FAQ MATCHING ---
    if not bot_response:
      if any(
          kw in query_lower
          for kw in [
              "purpose",
              "what is",
              "about",
              "app do",
              "platform",
              "exchange",
              "use it",
              "how can i use",
          ]
      ):
        bot_response = (
            "The **PJC Textbook/reference book Exchange Platform** is a student welfare"
            " initiative maintained by Prabhu Jagatbandhu College. It helps"
            " students pass down their old textbooks/reference books to juniors at affordable"
            " prices or buy what they need directly from seniors sustainably!"
        )
      elif any(
          kw in query_lower
          for kw in [
              "buy",
              "purchase",
              "get a book",
              "browse",
          ]
      ):
        bot_response = (
            "To buy a book, go to **'Browse available books'** from the sidebar."
            " You can filter listings by department, semester, or search by"
            " title/author. Once you find a book you like, click the **'📱"
            " WhatsApp QR'** button to instantly scan and chat with the seller"
            " on WhatsApp! Many listings now also show photos of the actual book."
        )
      elif any(
          kw in query_lower for kw in ["list", "sell", "upload", "add book", "photo", "picture", "image"]
      ):
        bot_response = (
            "To list a book for sale, go to the **'List a book for sale'**"
            " section from the sidebar. Fill out your book details, price,"
            " upload your WhatsApp number/email, set a 4-digit PIN along"
            " with a Secret Recovery Word, and **optionally upload a clear photo** of the book."
            " Photos make your listing much more attractive!"
        )
      elif any(
          kw in query_lower for kw in ["pin", "forgot", "password", "recover"]
      ):
        bot_response = (
            "If you forgot your 4-digit PIN to mark a book as sold or edit it,"
            " go to **'Browse available books'**, click on your book's"
            " **'Mark as Sold'** or **'Edit Listing'** button, and click on"
            " **'🔄 Forgot PIN?'**. Enter your Secret Recovery Word to"
            " automatically generate a new PIN!"
        )
      elif any(
          kw in query_lower for kw in ["whatsapp", "chat", "contact", "qr"]
      ):
        bot_response = (
            "When browsing books, you can click the **'📱 WhatsApp QR'** button"
            " next to any listing. It will generate a custom QR code containing"
            " a pre-filled message that you can scan with your phone camera to"
            " chat directly with the seller on WhatsApp."
        )
      elif any(
          kw in query_lower for kw in ["sold", "remove", "status", "delete"]
      ):
        bot_response = (
            "To mark a book as sold, navigate to **'Browse available"
            " books'**, click **'Mark as Sold'** on your listing, and enter your"
            " 4-digit seller PIN to securely update its status."
        )
      elif any(
          kw in query_lower
          for kw in [
              "department",
              "departments",
              "streams",
              "subjects",
              "how many",
          ]
      ):
        bot_response = (
            f"There are **{len(departments_list)} departments** listed on the"
            " platform, covering Science, Arts, Commerce, and professional"
            " courses like BBA and Law. You can view them all when listing or"
            " filtering books!"
        )
      elif any(kw in query_lower for kw in ["college", "prabhu", "pjc", "where"]):
        bot_response = (
            "This platform is maintained by **Prabhu Jagatbandhu College**"
            " (Andul-Mouri, Howrah, Pin-711302) as a student welfare initiative"
            " managed by Dr. Kisor Mukhopadhyay to help students pass down"
            " books sustainably."
        )
      else:
        bot_response = (
            "I'm not quite sure about that specific query. You can ask me"
            " questions about **what this app is**, **listing books**,"
            " **uploading photos**, **recovering your PIN**, **using WhatsApp QR codes**, or"
            " **marking books as sold**!"
        )

    st.session_state.chatbot_messages.append(
        {"role": "assistant", "content": bot_response}
    )
    with st.chat_message("assistant"):
      st.markdown(bot_response)

# ==========================================
# 5. ABOUT SECTION (Attractive Front-end Landing)
# ==========================================
else:
  # Attractive 3D-style About / Landing
  st.markdown(
      """
      <div class="hero-3d" style="margin-bottom: 2rem;">
        <span class="book-particle bp1">📚</span>
        <span class="book-particle bp3">📗</span>
        <span class="book-particle bp4">📘</span>
        <span class="book-particle bp7">📕</span>
        <div class="exchange-scene" style="right: 20px;">
          <span class="student">👩‍🎓</span>
          <span class="arrow">⇄</span>
          <span class="student">👨‍🎓</span>
        </div>
        <div class="hero-title" style="font-size: 2.2rem;">ℹ️ About PJC Textbook Exchange</div>
        <div class="hero-subtitle" style="font-size: 1.1rem; max-width: 620px;">
          A student welfare initiative that helps students of West Bengal save money by reusing textbooks & reference books sustainably.
        </div>
      </div>
      """,
      unsafe_allow_html=True,
  )

  # Feature cards in 3D style
  f1, f2, f3 = st.columns(3)

  with f1:
    st.markdown(
        """
        <div class="book-3d-card" style="text-align:center; min-height: 220px;">
          <div style="font-size: 3rem; margin-bottom: 0.5rem;" class="float-anim">📚</div>
          <h3 style="color:#145A32; margin: 0.3rem 0;">Pass It On</h3>
          <p style="color:#444; font-size: 0.95rem;">
            Sell your old semester books to juniors at fair prices and free up your shelf space.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

  with f2:
    st.markdown(
        """
        <div class="book-3d-card" style="text-align:center; min-height: 220px;">
          <div style="font-size: 3rem; margin-bottom: 0.5rem;" class="float-slow">💰</div>
          <h3 style="color:#145A32; margin: 0.3rem 0;">Save Money</h3>
          <p style="color:#444; font-size: 0.95rem;">
            Buy quality used textbooks directly from seniors — far cheaper than new copies.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

  with f3:
    st.markdown(
        """
        <div class="book-3d-card" style="text-align:center; min-height: 220px;">
          <div style="font-size: 3rem; margin-bottom: 0.5rem;" class="float-anim">📱</div>
          <h3 style="color:#145A32; margin: 0.3rem 0;">Instant Contact</h3>
          <p style="color:#444; font-size: 0.95rem;">
            Scan the WhatsApp QR on any listing and chat with the seller in seconds.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

  st.markdown("<br>", unsafe_allow_html=True)

  # How it works
  st.markdown(
      """
      <div class="section-header"><h3 style="margin:0; color:#145A32;">How It Works</h3></div>
      """,
      unsafe_allow_html=True,
  )

  h1, h2, h3, h4 = st.columns(4)
  steps = [
      ("1️⃣", "List or Browse", "Sellers upload book details + photo. Buyers filter by dept / semester."),
      ("2️⃣", "Secure PIN", "Every listing is protected by a 4-digit PIN + secret recovery word."),
      ("3️⃣", "WhatsApp Connect", "One-tap QR code opens a pre-filled chat with the seller."),
      ("4️⃣", "Mark Sold", "Seller marks the book sold with PIN — listing disappears from browse."),
  ]
  for col, (emoji, title, desc) in zip([h1, h2, h3, h4], steps):
    with col:
      st.markdown(
          f"""
          <div class="glass-card" style="text-align:center; min-height: 180px;">
            <div style="font-size: 2rem;">{emoji}</div>
            <h4 style="color:#145A32; margin: 0.4rem 0;">{title}</h4>
            <p style="font-size: 0.88rem; color:#555;">{desc}</p>
          </div>
          """,
          unsafe_allow_html=True,
      )

  st.markdown("<br>", unsafe_allow_html=True)

  st.markdown(
      """
      <div class="glass-card" style="text-align: center;">
        <p style="font-size: 1.1rem; color: #145A32; margin-bottom: 0.4rem;">
          <strong>Maintained by Dr. Kisor Mukhopadhyay</strong>
        </p>
        <p style="color: #666; margin: 0;">
          Prabhu Jagatbandhu College • Andul-Mouri, Howrah • Student Welfare Initiative
        </p>
      </div>
      """,
      unsafe_allow_html=True,
  )

# --- Footer ---
st.markdown(
    """
    <div class="custom-footer">
      Prabhu Jagatbandhu College • Student Welfare Initiative • Textbook Exchange Platform
    </div>
    """,
    unsafe_allow_html=True,
)
