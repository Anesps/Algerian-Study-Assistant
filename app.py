import streamlit as st
import os
from google import genai
import requests
from dotenv import load_dotenv

# Setup page layout (must be the first Streamlit command)
st.set_page_config(layout="centered", page_title="مساعد الدراسة الجزائري")

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
SERPER_API_KEY = os.getenv("SERPER_API_KEY")
SEARCH_ENGINE_CX = os.getenv("SEARCH_ENGINE_CX")

# Configure Gemini client
client = None
if GEMINI_API_KEY:
    client = genai.Client(api_key=GEMINI_API_KEY)

def generate_query(user_input, grade, section, subject):
    if not GEMINI_API_KEY:
        st.error("مفتاح GEMINI_API_KEY مفقود من ملف .env")
        return user_input # Fallback
    
    prompt = f"""Act as a search query optimizer.
Take the following user input, grade (السنة), section (الشعبة), and subject (المادة) for the Algerian high school curriculum.
Output ONLY a rigid 5-to-7 word Google Search query in Arabic. No intro, no quotes, no extra text.
Example: مذكرة فيزياء سنة ثالثة ثانوي علوم تجريبية

User Input: {user_input}
Grade: {grade}
Section: {section}
Subject: {subject}
"""

    try:
        if not client:
            return user_input
            
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text.strip().replace('"', '').replace("'", "")
    except Exception as e:
        st.error(f"خطأ في إنشاء البحث: {e}")
        return user_input

def fetch_docs(query):
    if not SERPER_API_KEY:
        st.error("مفتاح SERPER_API_KEY مفقود من ملف .env")
        return [{"title": "API Keys Missing", "link": "#"}]
    try:
        url = "https://google.serper.dev/search"
        
        # Append Algerian specific sites to the query
        search_query = f"{query} site:ency-education.com OR site:dzexams.com"
        
        payload = {
            "q": search_query
        }
        
        headers = {
            'X-API-KEY': SERPER_API_KEY,
            'Content-Type': 'application/json'
        }
        
        response = requests.request("POST", url, headers=headers, json=payload)
        response.raise_for_status()
        
        res = response.json()
        results = res.get('organic', [])[:3]
        
        docs = []
        for result in results:
            docs.append({
                'title': result.get('title'),
                'link': result.get('link')
            })
            
        if not docs:
            return [{"title": "No Results Found", "link": "#"}]
            
        return docs
    except Exception as e:
        st.error(f"خطأ في جلب النتائج: {e}")
        return [{"title": f"Error: {e}", "link": "#"}]


# Inject CSS for RTL alignment
st.markdown("""
<style>
    * {
        direction: rtl;
        text-align: right;
    }
    
    /* Ensure markdown lists are also RTL */
    ul, ol {
        direction: rtl;
        text-align: right;
    }
    
    /* Adjust buttons to look nice */
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state for app state
if 'app_state' not in st.session_state:
    st.session_state.app_state = 'welcome'

if 'messages' not in st.session_state:
    st.session_state.messages = []

def start_app():
    st.session_state.app_state = 'chat'

def process_query(user_text, grade, section, subject):
    st.session_state.messages.append({"role": "user", "content": user_text})
    with st.spinner('جاري البحث...'):
        search_query = generate_query(user_text, grade, section, subject)
        results = fetch_docs(search_query)
        
        if results and results[0]['title'] != "API Keys Missing":
            response_md = f"إليك أفضل 3 نتائج عن: **{search_query}**\n\n"
            for res in results:
                response_md += f"- [{res['title']}]({res['link']})\n"
        elif results and results[0]['title'] == "API Keys Missing":
            response_md = f"⚠️ يرجى إضافة مفاتيح Search API في ملف .env للبحث عن: **{search_query}**"
        else:
            response_md = f"عذراً، لم أتمكن من العثور على نتائج لطلبك (عبر البحث عن: {search_query})."
            
        st.session_state.messages.append({"role": "assistant", "content": response_md})

# Nested Dictionary mapping Grades -> Sections -> Subjects for the Algerian Curriculum
curriculum_data = {
    "سنة أولى ثانوي": {
        "جذع مشترك علوم وتكنولوجيا": ["رياضيات", "فيزياء", "علوم", "لغة عربية", "تاريخ وجغرافيا", "تربية إسلامية", "لغة فرنسية", "لغة إنجليزية", "تكنولوجيا"],
        "جذع مشترك آداب": ["لغة عربية", "تاريخ وجغرافيا", "تربية إسلامية", "لغة فرنسية", "لغة إنجليزية", "رياضيات", "معلوماتية"]
    },
    "سنة ثانية ثانوي": {
        "رياضيات": ["رياضيات", "فيزياء", "علوم", "لغة عربية", "فلسفة", "لغة أجنبية 1", "لغة أجنبية 2", "تاريخ وجغرافيا", "تربية إسلامية"],
        "علوم تجريبية": ["علوم", "فيزياء", "رياضيات", "لغة عربية", "فلسفة", "لغة أجنبية 1", "لغة أجنبية 2", "تاريخ وجغرافيا", "تربية إسلامية"],
        "تقني رياضي": ["هندسة", "فيزياء", "رياضيات", "لغة عربية", "فلسفة", "لغة أجنبية 1", "لغة أجنبية 2", "تاريخ وجغرافيا", "تربية إسلامية"],
        "تسيير واقتصاد": ["تسيير محاسبي ومالي", "اقتصاد ومناجمنت", "قانون", "رياضيات", "لغة عربية", "فلسفة", "لغة فرنسية", "لغة إنجليزية", "تاريخ وجغرافيا", "تربية إسلامية"],
        "آداب وفلسفة": ["فلسفة", "لغة عربية", "تاريخ وجغرافيا", "لغة فرنسية", "لغة إنجليزية", "رياضيات", "تربية إسلامية"],
        "لغات أجنبية": ["لغة فرنسية", "لغة إنجليزية", "لغة أجنبية 3 (إسبانية/ألمانية/إيطالية)", "لغة عربية", "فلسفة", "تاريخ وجغرافيا", "رياضيات", "تربية إسلامية"]
    },
    "سنة ثالثة ثانوي": {
        "رياضيات": ["رياضيات", "فيزياء", "علوم", "لغة عربية", "فلسفة", "لغة أجنبية 1", "لغة أجنبية 2", "تاريخ وجغرافيا", "تربية إسلامية"],
        "علوم تجريبية": ["علوم", "فيزياء", "رياضيات", "لغة عربية", "فلسفة", "لغة أجنبية 1", "لغة أجنبية 2", "تاريخ وجغرافيا", "تربية إسلامية"],
        "تقني رياضي": ["هندسة", "فيزياء", "رياضيات", "لغة عربية", "فلسفة", "لغة أجنبية 1", "لغة أجنبية 2", "تاريخ وجغرافيا", "تربية إسلامية"],
        "تسيير واقتصاد": ["تسيير محاسبي ومالي", "اقتصاد ومناجمنت", "قانون", "رياضيات", "لغة عربية", "فلسفة", "لغة فرنسية", "لغة إنجليزية", "تاريخ وجغرافيا", "تربية إسلامية"],
        "آداب وفلسفة": ["فلسفة", "لغة عربية", "تاريخ وجغرافيا", "لغة فرنسية", "لغة إنجليزية", "رياضيات", "تربية إسلامية"],
        "لغات أجنبية": ["لغة فرنسية", "لغة إنجليزية", "لغة أجنبية 3 (إسبانية/ألمانية/إيطالية)", "لغة عربية", "فلسفة", "تاريخ وجغرافيا", "رياضيات", "تربية إسلامية"]
    }
}

if st.session_state.app_state == 'welcome':
    st.title("مرحباً بك في مساعد الدراسة الجزائري")
    st.markdown("يرجى اختيار السنة والشعبة للبدء:")
    
    selected_grade = st.selectbox("سنة الدارسة (Grade):", list(curriculum_data.keys()))
    st.session_state.current_grade = selected_grade
    
    available_sections = list(curriculum_data[selected_grade].keys())
    selected_section = st.selectbox("الشعبة (Section):", available_sections)
    st.session_state.current_section = selected_section
    
    st.button("ابدأ (Start)", type="primary", on_click=start_app)

elif st.session_state.app_state == 'chat':
    
    grade = st.session_state.get('current_grade', list(curriculum_data.keys())[0])
    section = st.session_state.get('current_section', list(curriculum_data[grade].keys())[0])
    subjects = curriculum_data[grade].get(section, [])
    
    col1, col2, col3 = st.columns(3)
    pending_action = None
    with col1:
        if st.button("مذكرات دروس"):
            pending_action = "مذكرات دروس"
    with col2:
        if st.button("نماذج فروض واختبارات"):
            pending_action = "نماذج فروض واختبارات"
    with col3:
        if st.button("تمارين شاملة"):
            pending_action = "تمارين شاملة"
            
    st.divider()
    
    # Display chat history up to this point
    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).markdown(msg["content"])
        
    if not st.session_state.messages:
        with st.container():
            st.chat_message("assistant").write("مرحباً! كيف يمكنني مساعدتك في دراستك؟")
            
    # Position select_box properly before chat API execution but physically above input box
    selected_subject = st.selectbox("المادة:", subjects, key="subject_selector")
    
    # Needs to be right at bottom
    prompt = st.chat_input("اكتب رسالتك هنا...")
    
    if pending_action:
        process_query(pending_action, grade, section, selected_subject)
        st.rerun()
        
    if prompt:
        process_query(prompt, grade, section, selected_subject)
        st.rerun()
