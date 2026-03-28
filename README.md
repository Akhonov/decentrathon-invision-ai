AI Law Analyzer — это интеллектуальный модуль для анализа нормативно-правовых актов Республики Казахстан. Система помогает юристам и 
госслужащим быстро находить взаимосвязи, противоречия и наслоения в огромных массивах законодательства (Кодексы, Законы, Указы).

Это делается один раз при создании проекта.
python -m venv .venv
.venv\Scripts\activate


Установка библиотек
Это база, без которой код не поймет, что такое ИИ.
pip install langchain langchain-community langchain-text-splitters langchain-huggingface pypdf sentence-transformers chromadb

Запуск анализатора
python main.py