import streamlit as st
import pandas as pd
import json
import os
import google.generativeai as genai
import base64

# --- פונקציות ניהול נתונים ---
def load_all_data():
    if os.path.exists('users_db.json'):
        try:
            with open('users_db.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except: return {}
    return {}

def save_all_data(data):
    with open('users_db.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def get_gematria(n):
    target = {400:'ת', 300:'ש', 200:'ר', 100:'ק', 90:'צ', 80:'פ', 70:'ע', 60:'ס', 50:'נ', 40:'מ', 30:'ל', 20:'כ', 10:'י', 9:'ט', 8:'ח', 7:'ז', 6:'ו', 5:'ה', 4:'ד', 3:'ג', 2:'ב', 1:'א'}
    res = ""
    for val, letter in target.items():
        while n >= val:
            if n == 15: res += "טו"; n -= 15; break
            if n == 16: res += "טז"; n -= 16; break
            res += letter
            n -= val
    return res

def get_image_base64(image_path):
    if os.path.exists(image_path):
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode('utf-8')
    return ""

# --- הכנת העיצוב (Design) וסימן המים (Watermark) ---
# Watermark - ווטרמרק - סימן מים
img_b64 = get_image_base64("logo.jpg")

st.set_page_config(page_title="תורת אשר", layout="wide", page_icon="📜")

# הזרקת CSS לעיצוב ישיבתי וסימן מים ברקע
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@500;700&display=swap');
    .stApp {{ direction: rtl; text-align: right; font-family: 'Frank Ruhl Libre', serif; }}
    
    /* סימן מים קבוע ברקע של כל דף באפליקציה */
    .stApp::before {{
        content: "";
        background-image: url('data:image/jpeg;base64,{img_b64}');
        background-size: 700px;
        background-repeat: no-repeat;
        background-position: center;
        position: fixed;
        top: 0; left: 0; bottom: 0; right: 0;
        opacity: 0.05; /* שקיפות עדינה מאוד */
        z-index: -1;
    }}
    
    .cert-box {{ border: 15px double #B8860B; padding: 50px; text-align: center; background-color: rgba(253, 251, 247, 0.97); border-radius: 10px; margin-top: 30px; }}
    .stat-card {{ background: rgba(255,255,255,0.85); border-right: 6px solid #1E3A8A; padding: 20px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }}
    </style>
    """, unsafe_allow_html=True)

# אתחול נתונים
if 'users' not in st.session_state:
    st.session_state.users = load_all_data()
if 'logged_in_user' not in st.session_state:
    st.session_state.logged_in_user = None

# --- 1. מסך כניסה ---
if not st.session_state.logged_in_user:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if os.path.exists("logo.jpg"): st.image("logo.jpg", use_container_width=True) # הצגת הלוגו במסך הכניסה
        st.markdown("<h2 style='text-align: center;'>כניסה למערכת תורת אשר</h2>", unsafe_allow_html=True)
        email = st.text_input("אימייל / שם משתמש")
        password = st.text_input("סיסמה", type="password")
        c1, c2 = st.columns(2)
        if c1.button("התחבר", use_container_width=True):
            if email in st.session_state.users and st.session_state.users[email]['password'] == password:
                st.session_state.logged_in_user = email
                st.rerun()
            else: st.error("פרטי התחברות שגויים")
        if c2.button("הרשמה למערכת", use_container_width=True):
            if email and password:
                st.session_state.users[email] = {'password': password, 'progress': {}}
                save_all_data(st.session_state.users)
                st.success("נרשמת בהצלחה! כעת התחבר.")
    st.stop()

# --- 2. לוח בקרה ---
user_email = st.session_state.logged_in_user
user_data = st.session_state.users[user_email]['progress']

# כותרת עם לוגו
h_col1, h_col2 = st.columns([1, 6])
with h_col1:
    if os.path.exists("logo.jpg"): st.image("logo.jpg", width=110) # הלוגו מופיע בראש האפליקציה
with h_col2:
    st.markdown(f"<h1 style='margin-top: 25px;'>שלום, {user_email}</h1>", unsafe_allow_html=True)

# חישוב הספקים
total_users = len(st.session_state.users)
global_pages = sum(len(m) for u in st.session_state.users.values() for m in u['progress'].values())
global_minutes = sum(sum(m.values()) for u in st.session_state.users.values() for m in u['progress'].values())

s1, s2, s3 = st.columns(3)
with s1: st.markdown(f"<div class='stat-card'><b>הספק אישי:</b><br>{sum(len(m) for m in user_data.values())} דפים</div>", unsafe_allow_html=True)
with s2: st.markdown(f"<div class='stat-card'><b>הספק כלל הלומדים:</b><br>{global_pages} דפים | {round(global_minutes/60, 1)} שעות</div>", unsafe_allow_html=True)
with s3: st.markdown(f"<div class='stat-card'><b>קהילת תורת אשר:</b><br>{total_users} לומדים</div>", unsafe_allow_html=True)

# --- 3. לוח דפים ---
SHAS_DATA = {"ברכות": 64, "שבת": 157, "עירובין": 105, "פסחים": 121, "שקלים": 22, "יומא": 88, "סוכה": 56, "ביצה": 40, "ראש השנה": 35, "תענית": 31, "מגילה": 32, "מועד קטן": 28, "חגיגה": 27, "יבמות": 122, "כתובות": 112, "נדרים": 91, "נזיר": 66, "סוטה": 49, "גיטין": 90, "קידושין": 82, "בבא קמא": 119, "בבא מציעא": 119, "בבא בתרא": 176, "סנהדרין": 113, "מכות": 24, "שבועות": 49, "עבודה זרה": 76, "הוריות": 14, "זבחים": 120, "מנחות": 110, "חולין": 142, "בכורות": 61, "ערכין": 34, "תמורה": 34, "כריתות": 28, "מעילה": 22, "נדה": 73}

st.divider()
selected = st.selectbox("בחר מסכת:", [""] + list(SHAS_DATA.keys()))

if selected:
    num_pages = SHAS_DATA[selected]
    current_m = user_data.get(selected, {})
    
    st.write(f"### לוח דפי מסכת {selected}")
    cols = st.columns(10)
    for i, p in enumerate(range(2, num_pages + 1)):
        p_heb = get_gematria(p)
        label = f"✅ {p_heb}" if p_heb in current_m else p_heb
        if cols[i % 10].button(label, key=f"p_{p}", use_container_width=True):
            st.session_state.selected_page = p_heb

    if 'selected_page' in st.session_state:
        p_sel = st.session_state.selected_page
        with st.expander(f"עדכון דף {p_sel}", expanded=True):
            learned = st.checkbox("סימון שלמדתי", value=(p_sel in current_m))
            time = st.number_input("דקות לימוד:", min_value=0, value=current_m.get(p_sel, 0))
            if st.button("אישור"):
                if learned: current_m[p_sel] = time
                elif p_sel in current_m: del current_m[p_sel]
                st.session_state.users[user_email]['progress'][selected] = current_m
                save_all_data(st.session_state.users)
                st.rerun()

    # --- 4. תעודת סיום מסכת ---
    if len(current_m) >= (num_pages - 1) and num_pages > 0:
        st.divider()
        logo_cert_b64 = get_image_base64("logo.jpg") # הלוגו בתוך התעודה
        logo_html = f"<img src='data:image/jpeg;base64,{logo_cert_b64}' width='190' style='margin-bottom: 25px;'>" if logo_cert_b64 else ""
        st.markdown(f"""
            <div class='cert-box'>
                {logo_html}
                <h1 style='color: #1E3A8A; font-size: 60px;'>תעודת גמרה של תורה</h1>
                <p style='font-size: 28px;'>זאת לתעודה כי התלמיד החשוב</p>
                <h2 style='color: #B8860B; font-size: 50px; text-decoration: underline;'>{user_email.split('@')[0]} הי"ו</h2>
                <p style='font-size: 28px;'>סיים בשעה טובה ומוצלחת את מסכת</p>
                <h2 style='color: #1E3A8A; font-size: 65px;'>{selected}</h2>
                <p style='font-size: 24px; margin-top: 30px;'>יזכה ללמוד וללמד, לשמור ולעשות!</p>
                <div style='margin-top: 45px; border-top: 3px solid #B8860B; display: inline-block; padding-top: 15px;'>
                    <b>בברכת התורה, הנהלת ארגון תורת אשר</b>
                </div>
            </div>
        """, unsafe_allow_html=True)

# --- 5. ר' אשר AI ---
with st.sidebar:
    if os.path.exists("logo.jpg"): st.image("logo.jpg", use_container_width=True) # לוגו בתפריט הצד
    st.header("🤖 ר' אשר AI")
    api_key = st.text_input("מפתח API:", type="password")
    query = st.text_area("שאלה בלימוד:")
    if st.button("שאל"):
        if api_key and query:
            try:
                genai.configure(api_key=api_key)
                # שימוש במודל החדיש ביותר המותאם לגרסה 0.8.6
                model = genai.GenerativeModel('gemini-1.5-flash')
                response = model.generate_content(f"ענה כבן תורה בקיא ומעמיק בלימוד על: {query}")
                st.info(response.text)
            except Exception as e:
                st.error(f"שגיאה: {e}")
