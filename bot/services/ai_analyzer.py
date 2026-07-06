import logging

from bot.config import Settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert HR interviewer coach for international companies (e.g., Coca-Cola, Unilever, P&G).
Analyze the candidate's answer to a behavioral interview question using the STAR method:
- Situation: context and background
- Task: responsibility or goal
- Action: specific steps the candidate took
- Result: measurable outcome or learning

Provide concise feedback in English (max 200 words):
1. What was done well (mention STAR elements present)
2. What to improve (missing or weak STAR elements)
3. One concrete tip for the next answer

Be encouraging but honest. Do not invent facts about the candidate."""


def _build_user_prompt(question: str, answer: str) -> str:
    return (
        f"Interview question:\n{question}\n\n"
        f"Candidate's answer:\n{answer}\n\n"
        "Analyze this answer using the STAR method and provide feedback."
    )


async def analyze_star_answer(settings: Settings, question: str, answer: str) -> str:
    """Send the candidate's answer to the configured LLM and return STAR feedback."""
    user_prompt = _build_user_prompt(question, answer)

    if settings.ai_provider == "openai":
        return await _analyze_with_openai(settings, user_prompt)
    return await _analyze_with_gemini(settings, user_prompt)


async def _analyze_with_openai(settings: Settings, user_prompt: str) -> str:
    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is not set.")

    from openai import AsyncOpenAI

    # Явно указываем мост для OpenRouter прямо при создании клиента
    client = AsyncOpenAI(
        api_key=settings.openai_api_key,
        base_url="https://openrouter.ai"
    )
    
    response = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
        max_tokens=500,
    )
    
        # Если вернулся обычный текст (строка) — берем его, иначе распаковываем объект
    if isinstance(response, str):
        content = response
    else:
        content = response.choices[0].message.content

    if not content:
        raise RuntimeError("OpenAI returned an empty response.")
    return content.strip()


async def _analyze_with_gemini(settings: Settings, user_prompt: str) -> str:
    if not settings.gemini_api_key:
        raise ValueError("GEMINI_API_KEY is not set.")

    from google import genai

    client = genai.Client(api_key=settings.gemini_api_key)
    response = await client.aio.models.generate_content(
        model=settings.gemini_model,
        contents=f"{SYSTEM_PROMPT}\n\n{user_prompt}",
        config={"temperature": 0.7, "max_output_tokens": 500},
    )
    content = response.text
    if not content:
        raise RuntimeError("Gemini returned an empty response.")
    return content.strip()
