import streamlit as st
import requests

st.set_page_config(page_title="inVision U Dashboard", layout="wide")

st.title("🎓 inVision U: AI Скрининг Кандидатов")
st.write("Панель приемной комиссии для анализа эссе и выявления талантов.")


essay_input = st.text_area("Введите мотивационное эссе кандидата:", height=200)

if st.button("Проанализировать кандидата"):
    if essay_input:
        with st.spinner('AI проводит оценку...'):
            response = requests.post(
                "http://127.0.0.1:8000/analyze",
                json={"candidate_id": "manual_input", "essay_text": essay_input}
            )

            if response.status_code == 200:
                data = response.json()

                col1, col2, col3 = st.columns(3)
                col1.metric("Рейтинг (Score)", f"{data['score']}/100")
                col2.metric("Вероятность ИИ", f"{int(data['ai_probability'] * 100)}%")

                st.subheader("💡 Сильные стороны:")
                for s in data['strengths']:
                    st.markdown(f"- **{s}**")

                st.subheader("📝 Вердикт AI (Саммари):")
                st.info(data['summary'])
            else:
                st.error("Ошибка при подключении к серверу анализа.")
    else:
        st.warning("Пожалуйста, введите текст эссе.")