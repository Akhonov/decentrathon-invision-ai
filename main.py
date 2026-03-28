import os
import warnings

# Игнорируем предупреждения о старых версиях библиотек, чтобы терминал был чистым
warnings.filterwarnings("ignore", category=UserWarning)

from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# --- НАСТРОЙКИ ---
DATA_PATH = "data/"
DB_PATH = "vector_db"  # Папка, где будет храниться "память" ИИ


def start_pipeline():
    print("1. Загрузка документов из папки 'data'...")
    if not os.path.exists(DATA_PATH):
        os.makedirs(DATA_PATH)
        print(f"(!) Папка '{DATA_PATH}' была пуста. Добавьте туда PDF файлы и запустите снова.")
        return

    # Загружаем все PDF файлы из папки data
    loader = DirectoryLoader(DATA_PATH, glob="./*.pdf", loader_cls=PyPDFLoader)
    docs = loader.load()

    if not docs:
        print("(!) В папке 'data' не найдено PDF файлов.")
        return

    print(f"--- Успешно загружено страниц: {len(docs)}")

    # 2. Разбиение текста на чанки
    print("2. Индексация текста (разбиение на фрагменты)...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    splits = text_splitter.split_documents(docs)

    # 3. Использование эмбеддингов (Модель ИИ)
    print("3. Загрузка модели ИИ (HuggingFace)...")
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

    # 4. Создание векторного хранилища
    print("4. Создание базы знаний...")
    vectorstore = Chroma.from_documents(documents=splits, embedding=embeddings)

    return vectorstore


def search_law(vectorstore, query):
    # Ищем топ-4 релевантных фрагмента
    results = vectorstore.similarity_search(query, k=4)

    print(f"\n" + "=" * 50)
    print(f"РЕЗУЛЬТАТЫ АНАЛИЗА ПО ЗАПРОСУ: '{query}'")
    print("=" * 50)

    if not results:
        print("Ничего не найдено.")
        return

    for i, res in enumerate(results):
        # Извлекаем метаданные: имя файла и страницу
        source_name = os.path.basename(res.metadata.get('source', 'Неизвестный источник'))
        page = res.metadata.get('page', '?')

        print(f"\nФРАГМЕНТ №{i + 1}")
        print(f"Документ: {source_name} | Страница: {page}")
        print(f"Текст: {res.page_content[:600]}...")  # Показываем первые 600 символов
        print("-" * 20)


# --- ЗАПУСК ---
if __name__ == "__main__":
    db = start_pipeline()

    if db:
        print("\n[СИСТЕМА ГОТОВА] Введите ваш вопрос о законах РК.")
        print("(Введите 'exit' или 'выход' для завершения)")

        while True:
            user_input = input("\nВопрос: ")
            if user_input.lower() in ['exit', 'выход', 'quit']:
                print("Завершение работы...")
                break

            if user_input.strip():
                search_law(db, user_input)
            else:
                print("Пожалуйста, введите текст запроса.")