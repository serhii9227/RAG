import streamlit as st
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
import os
from dotenv import load_dotenv
from prompts import (
    CLASSIFY_PROMPT, 
    PROMPT_TYPE_A, 
    PROMPT_TYPE_B, 
    PROMPT_TYPE_C, 
    TOPIC_EXTRACTION_PROMPT
)
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
import pandas as pd

# Завантаження змінних середовища
load_dotenv()

# Ініціалізація сесії
if "messages" not in st.session_state:
    st.session_state.messages = []
if "requests_history" not in st.session_state:
    st.session_state.requests_history = []

# Налаштування сторінки
st.set_page_config(
    page_title="Математичний Репетитор",
    page_icon="📚",
    layout="wide"
)

# Заголовок
st.title("📚 Математичний Репетитор")
st.markdown("Задайте питання з математики, і я допоможу вам!")

# Функції
def classify_query(classify_chain, question):
    """Класифікує запит користувача"""
    query_type = classify_chain.invoke({"question": question})
    query_type = query_type.strip().upper()
    if query_type not in ["A", "B", "C"]:
        query_type = "B"
    return query_type

def query_llm_with_context(question, llm, prompt_template, vectorstore, k=10):
    """Генерує відповідь з контекстом"""
    docs = vectorstore.similarity_search(question, k=k)
    context = "\n\n---\n\n".join([doc.page_content for doc in docs])
    
    chain = prompt_template | llm | StrOutputParser()
    
    response = chain.invoke({
        'context': context,
        'question': question
    })
    
    return response

def identify_topic_with_context(question, llm, prompt_template, vectorstore, k=10):
    """Визначає тему запиту"""
    docs = vectorstore.similarity_search(question, k=k)
    context = "\n\n---\n\n".join([doc.page_content for doc in docs])
    
    chain = prompt_template | llm | StrOutputParser()
    
    response = chain.invoke({
        'context': context,
        'question': question
    })
    
    return response

# Ініціалізація компонентів (кешування)
@st.cache_resource
def load_vectorstore():
    embeddings = OpenAIEmbeddings(
        api_key=os.getenv("OPENAI_API_KEY"),
        model="text-embedding-3-small"
    )
    vectorstore = Chroma(
        persist_directory="./db",
        embedding_function=embeddings
    )
    return vectorstore

@st.cache_resource
def load_llm():
    return ChatOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        model="gpt-4o-mini",
        temperature=0.0 
    )

@st.cache_resource
def load_classify_chain(llm):
    classify_prompt = ChatPromptTemplate.from_template(CLASSIFY_PROMPT)
    return classify_prompt | llm | StrOutputParser()

# Завантаження компонентів
try:
    vectorstore = load_vectorstore()
    llm = load_llm()
    classify_chain = load_classify_chain(llm)
    
    prompts = {
        "A": PROMPT_TYPE_A,
        "B": PROMPT_TYPE_B,
        "C": PROMPT_TYPE_C
    }
except Exception as e:
    st.error(f"Помилка ініціалізації: {e}")
    st.stop()

# Бічна панель з налаштуваннями
with st.sidebar:
    st.header("⚙️ Налаштування")
    k_slider = st.slider(
        "Кількість фрагментів контексту (k)",
        min_value=1,
        max_value=20,
        value=10,
        help="Скільки фрагментів з підручника використовувати для контексту"
    )
    
    show_metadata = st.checkbox(
        "Показувати метадані",
        value=True,
        help="Показувати тип запиту та тему"
    )
    
    if st.button("🗑️ Очистити історію"):
        st.session_state.messages = []
        st.session_state.requests_history = []
        st.rerun()
    
    # Таблиця історії
    if st.session_state.requests_history:
        st.header("📊 Історія запитів")
        df_history = pd.DataFrame(st.session_state.requests_history)
        st.dataframe(
            df_history[['question', 'type', 'topic']],
            use_container_width=True,
            hide_index=True
        )

# Відображення історії розмови
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Показуємо метадані якщо вони є
        if show_metadata and "metadata" in message:
            metadata = message["metadata"]
            col1, col2 = st.columns(2)
            with col1:
                st.caption(f"**Тип:** {metadata.get('type', 'N/A')}")
            with col2:
                st.caption(f"**Тема:** {metadata.get('topic', 'N/A')}")

# Поле введення
if prompt_input := st.chat_input("Задайте питання з математики..."):
    # Додавання запиту користувача до історії
    st.session_state.messages.append({"role": "user", "content": prompt_input})
    with st.chat_message("user"):
        st.markdown(prompt_input)
    
    # Генерація відповіді
    with st.chat_message("assistant"):
        try:
            # Крок 1: Класифікація
            with st.spinner("🔍 Аналізую тип запиту..."):
                query_type = classify_query(classify_chain, prompt_input)
            
            # Крок 2: Генерація відповіді
            with st.spinner("💭 Генерую відповідь..."):
                template_answer = prompts.get(query_type)
                prompt_answer = ChatPromptTemplate.from_template(template_answer)
                
                answer = query_llm_with_context(
                    question=prompt_input,
                    llm=llm,
                    prompt_template=prompt_answer,
                    vectorstore=vectorstore,
                    k=k_slider
                )
            
            # Крок 3: Визначення теми
            with st.spinner("📖 Визначаю тему..."):
                template_topic = TOPIC_EXTRACTION_PROMPT
                prompt_topic = ChatPromptTemplate.from_template(template_topic)
                
                topic = identify_topic_with_context(
                    question=prompt_input,
                    llm=llm,
                    prompt_template=prompt_topic,
                    vectorstore=vectorstore,
                    k=k_slider
                )
            
            # Відображення відповіді
            st.markdown(answer)
            
            # Збереження в історію
            request_data = {
                'question': prompt_input,
                'type': query_type,
                'topic': topic,
                'answer': answer
            }
            st.session_state.requests_history.append(request_data)
            
            # Додавання до повідомлень з метаданими
            metadata = {
                'type': query_type,
                'topic': topic
            }
            st.session_state.messages.append({
                "role": "assistant", 
                "content": answer,
                "metadata": metadata
            })
            
            # Показуємо метадані
            if show_metadata:
                col1, col2 = st.columns(2)
                with col1:
                    type_labels = {
                        "A": "🔧 Розв'язати задачу",
                        "B": "💡 Пояснити",
                        "C": "📝 Дай задачу"
                    }
                    st.caption(f"**Тип:** {type_labels.get(query_type, query_type)}")
                with col2:
                    st.caption(f"**Тема:** {topic}")
                    
        except Exception as e:
            error_msg = f"Помилка: {e}"
            st.error(error_msg)
            st.session_state.messages.append({"role": "assistant", "content": error_msg})