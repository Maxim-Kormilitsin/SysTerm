import os
from gigachat import GigaChat
from dotenv import load_dotenv
import json

load_dotenv()

GIGA_TOKEN = os.getenv("GIGA_TOKEN")

def get_new_card(role, exclude_titles=None):
    if not GIGA_TOKEN:
        return {"title": "Ошибка", "role": "Система", "content": "Токен не найден в .env файле!"}

    exclude_str = ", ".join(exclude_titles) if exclude_titles else "нет"

    prompt = f"""
    Ты - эксперт в IT. Придумай одну карточку для обучения по роли: {role}.
    Ответ должен быть содержательным (от 10 до 20 предложений) и не быть заведомо ложным
    В секторе программирования обязательно приводить пример 
    Нужно объяснять читателю что за тема, как работает и т.д., чтобы было что-то новое и понятное, ведь приложение обучающее
    Карточки не должны повторяться - никаких повторений карточек!  
    УЖЕ ЕСТЬ ТЕМЫ: {exclude_str}
    Верни ответ СТРОГО в формате JSON:
    {{
        "title": "Название технологии",
        "role": "{role}",
        "content": "Подробное объяснение (до 1000 знаков)"
    }}
    Отвечай только JSON-объектом.
    """

    try:
        with GigaChat(credentials=GIGA_TOKEN, verify_ssl_certs=False) as giga:
            response = giga.chat(prompt)
            res_text = response.choices[0].message.content.strip()
            if "```" in res_text:
                res_text = res_text.split("```")[1].replace("json", "").strip()

            return json.loads(res_text)
    except Exception as e:
        return {"title": "Ошибка", "role": role, "content": f"Ошибка связи: {str(e)}"}