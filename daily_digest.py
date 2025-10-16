#!/usr/bin/env python3
import os, time, feedparser, hashlib, requests
from newspaper import Article

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

RSS_FEEDS = [
    "https://www.reutersagency.com/feed/?best-topics=economics",
    "https://valor.globo.com/rss/",
    "https://feeds.folha.uol.com.br/mercado/rss091.xml",
    "https://www.infomoney.com.br/feed/",
    "https://www.bloomberg.com/feed/podcast/etf-report.xml",
]

def fetch_articles():
    entries = []
    for url in RSS_FEEDS:
        try:
            d = feedparser.parse(url)
            for e in d.entries:
                entries.append({"title": e.title, "link": e.link})
        except Exception as ex:
            print("Erro no feed:", url, ex)
    return entries

def fetch_text(url):
    try:
        art = Article(url)
        art.download(); art.parse()
        return art.text[:3000]
    except:
        return ""

def summarize(prompt):
    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {OPENAI_API_KEY}", "Content-Type":"application/json"}
    data = {
        "model": "gpt-4o-mini",
        "messages": [{"role":"user","content":prompt}],
        "max_tokens": 400,
        "temperature": 0.2
    }
    r = requests.post(url, headers=headers, json=data)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

def build_prompt(articles):
    p = ("Gere um resumo diário, em português, dos principais assuntos do dia sobre "
         "finanças, investimentos e economia. Use linguagem natural e objetiva, "
         "com subtítulos curtos e bullet points. "
         "Liste de 5 a 10 tópicos principais e inclua uma frase de impacto ou conclusão no final.\n\n")
    for a in articles[:10]:
        p += f"Título: {a['title']}\nTexto: {a.get('text','')}\n\n"
    return p

def send_telegram(text):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("Telegram não configurado.")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode":"HTML"})

def main():
    arts = fetch_articles()
    for a in arts[:10]:
        a["text"] = fetch_text(a["link"])
        time.sleep(1)
    prompt = build_prompt(arts)
    summary = summarize(prompt)
    print(summary)
    send_telegram(summary)

if __name__ == "__main__":
    main()
