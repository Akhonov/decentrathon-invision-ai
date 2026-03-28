# main.py
import json
import os
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
import openai

app = FastAPI(title="inVision U - AI Screening API")
load_dotenv()

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class CandidateEssay(BaseModel):
    candidate_id: str
    essay_text: str


class EssayAnalysis(BaseModel):
    ai_probability: float
    strengths: list[str]
    score: int
    summary: str


@app.post("/analyze", response_model=EssayAnalysis)
async def analyze_essay(candidate: CandidateEssay):
    system_prompt = """
    Ты — эксперт приемной комиссии инновационного университета inVision U. 
    Проанализируй эссе абитуриента. Ищи маркеры лидерского потенциала, мотивации, готовности к росту и преодолению трудностей.

    Оцени вероятность того, что текст сгенерирован ИИ (от 0.0 до 1.0).
    Выдели 2-3 главные сильные стороны кандидата на основе текста.
    Оцени потенциал кандидата от 0 до 100.
    Напиши краткое саммари (2-3 предложения) для жюри: почему стоит или не стоит обратить внимание на кандидата.

    ВЕРНИ ОТВЕТ СТРОГО В ФОРМАТЕ JSON:
    {
      "ai_probability": 0.1,
      "strengths": ["Лидерство", "Упорство"],
      "score": 85,
      "summary": "Кандидат показал сильную..."
    }
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": candidate.essay_text}
            ]
        )

        result = json.loads(response.choices[0].message.content)

        return EssayAnalysis(
            ai_probability=result.get("ai_probability", 0.0),
            strengths=result.get("strengths", []),
            score=result.get("score", 0),
            summary=result.get("summary", "Анализ не удался")
        )


    except Exception as e:
        return EssayAnalysis(
            ai_probability=0.0,
            strengths=["Ошибка при обращении к ИИ"],
            score=0,
            summary=f"Произошла техническая ошибка: {str(e)}"
        )