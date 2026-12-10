import streamlit as st
from openai import OpenAI
from pypdf import PdfReader

st.set_page_config(page_title="مساعد ملفات PDF", page_icon="📄")
st.title("📄 اسأل ملف PDF")

if "OPENAI_API_KEY" not in st.secrets:
    st.error("يرجى إضافة OPENAI_API_KEY في إعدادات Secrets على Streamlit.")
    st.stop()

client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

if "chat" not in st.session_state:
    st.session_state.chat = []


def extract_pdf_text(uploaded_file) -> str:
    reader = PdfReader(uploaded_file)
    pages_text = []
    for idx, page in enumerate(reader.pages, start=1):
        txt = page.extract_text() or ""
        if txt.strip():
            pages_text.append(f"--- صفحة {idx} ---\n{txt}")
    return "\n\n".join(pages_text)


def ask_ai(question: str, pdf_text: str) -> str:
    prompt = (
        "أجب عن السؤال بالاعتماد على نص ملف PDF التالي فقط. "
        "إذا لم تجد الإجابة في النص، فوضّح ذلك بوضوح.\n\n"
        f"محتوى الملف:\n{pdf_text[:120000]}\n\n"
        f"السؤال: {question}"
    )
    response = client.responses.create(
        model="gpt-4o-mini",
        input=prompt,
    )
    return response.output_text


uploaded_pdf = st.file_uploader("ارفع ملف PDF نصي", type=["pdf"])

if uploaded_pdf is not None:
    pdf_text = extract_pdf_text(uploaded_pdf)
    if not pdf_text.strip():
        st.warning("لم يتم العثور على نص قابل للقراءة في هذا الملف. تأكد أنه PDF نصي وليس صورة ممسوحة.")
    else:
        for role, msg in st.session_state.chat:
            with st.chat_message(role):
                st.write(msg)

        q = st.chat_input("اكتب سؤالك حول الملف...")
        if q:
            st.session_state.chat.append(("user", q))
            with st.chat_message("user"):
                st.write(q)

            with st.chat_message("assistant"):
                with st.spinner("جاري تحليل الملف والإجابة..."):
                    answer = ask_ai(q, pdf_text)
                    st.write(answer)

            st.session_state.chat.append(("assistant", answer))
else:
    st.info("ارفع ملف PDF للبدء.")
