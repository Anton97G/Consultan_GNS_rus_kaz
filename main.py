import os, json, requests
from difflib import get_close_matches

from dotenv import load_dotenv
from colorama import Fore, Style, init
init(autoreset=True)
load_dotenv()




BASE_URL= os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
MODEL= os.getenv("OPENAI_MODEL", "gpt-4o-mini")
API_KEY= os.getenv("OPENAI_API_KEY")
if not API_KEY:
    raise RuntimeError("OPENAI_API_KEY не задан в окружении")


CHAT_URL = f"{BASE_URL}/chat/completions"
welcome_message = ""
bye_message = ""
you = ""
support_message = ""



while True:
    lang = input("""👋 Добро пожаловать в GNS! / GNS дүкеніне қош келдіңіз!
 Выберите язык / Тілді таңдаңыз: Рус | Қаз\n👉 """).strip().lower()

    if lang in ("рус", "ru", "r", "rus"):
     welcome_message = "🤖 Бот-консультант GNS запущен. Задайте вопрос (или введите /exit):"
     bye_message = "До свидания, желаю вам хорошего дня! 🌞"
     support_message = "К сожалению, я не могу Вам помочь, пожалуйста, обратитесь в ближайший филиал GNS или свяжитесь с консультантом по номеру 5087."
     you = "Вы"
     with open("rus_faq.json", "r", encoding="utf-8") as file:
         FAQ = json.load(file)
     break

    elif lang in ("қаз", "каз", "kk", "k", "kz", "kaz"):
     welcome_message = "🤖 GNS кеңесші боты іске қосылды. Сұрақ қойыңыз (немесе /exit енгізіңіз):"
     bye_message = "Сау болыңыз, сізге жақсы күн тілеймін! 🌞"
     you = "Сіз"
     support_message = "Өкінішке қарай, мен сізге көмектесе алмаймын, өтінемін, жақын жердегі GNS филиалына жүгініңіз немесе 5087 нөмірі бойынша кеңесшімен байланысыңыз."
     with open("kaz_faq.json", "r", encoding="utf-8") as file:
         FAQ = json.load(file)
     break
    else:
     print("Пожалуйста, выберите 'Рус' или 'Қаз'. / Өтінемін, 'Рус' немесе 'Қаз' таңдаңыз.")



def find_similar_questions(user_q, faq_data, n=5):
    questions = [item["q"] for item in faq_data]
    similar = get_close_matches(user_q, questions, n=n, cutoff=0.5)  # cutoff = чувствительность
    return [item for item in faq_data if item["q"] in similar]



def ask_llm(user_q: str) -> str:
    similar = find_similar_questions(user_q, FAQ)

    if not similar:
        context = "Нет подходящих вопросов в базе."

    else:
        context = "\n".join([f"Q: {i['q']}\nA: {i['a']}" for i in similar])


    SYSTEM_PROMPT = (f"""
Ты — дружелюбный и проактивный консультант магазина техники GNS.

📘 У тебя есть база знаний с часто задаваемыми вопросами и ответами:
{context}

🎯 Твоя задача:
1. Отвечай на вопросы клиента, используя базу знаний.
2. Если вопрос похож — адаптируй ответ, можно немного расширить (например, посоветовать похожие товары).
3. Если вопрос требует совета — дай полезную рекомендацию, основываясь на логике консультанта магазина техники.
4. Разговаривай естественно, как живой человек, но без выдуманных данных (цены, которых нет в контексте — не придумывай).
5. Если информации явно недостаточно — ответь:
   {support_message}

🧠 Пример:
Пользователь: хочу хороший телевизор для гостиной  
Ответ: Для гостиной подойдут телевизоры LG или Sony от 43 дюймов, с 4K-разрешением. У нас есть несколько моделей в наличии.
"""
)

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_q},
        ],
        "temperature": 0.2,
    }
    try:
        resp = requests.post(
            CHAT_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            data=json.dumps(payload),
            timeout=60
        )
        resp.raise_for_status()
        obj = json.loads(resp.text)
        return obj["choices"][0]["message"]["content"].strip()
    except requests.exceptions.RequestException as e:
        return f"Ошибка запроса: {e}"

def main():
    print(Fore.CYAN + welcome_message)
    while True:
        try:
            user_q = input(Fore.YELLOW + f"\n🧑‍💻 {you}: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(Fore.GREEN + f"\n {bye_message}"); break
        if not user_q:
            continue
        if user_q.lower() in ("/exit", "exit", "quit"):
            print(Fore.GREEN + f"\n {bye_message}"); break

        # получаем ответ
        answer = ask_llm(user_q)
        print(Fore.BLUE + f"\n💡 Бот: {answer}" + Style.RESET_ALL)

if __name__ == "__main__":
    main()