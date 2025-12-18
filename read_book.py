import pymupdf
from PIL import Image
import base64
import re
import io
from openai import OpenAI
import os


def clean_for_embeddings(text):

    text = re.sub(r'```markdown', '', text, flags=re.IGNORECASE)
    text = re.sub(r'```', '', text)
    
    text = re.sub(r'(^|\n)markdown\s*', r'\1', text, flags=re.IGNORECASE)
    
    text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
    
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    text = re.sub(r'  +', ' ', text)
    
    text = '\n'.join(line.strip() for line in text.split('\n'))

    text = re.sub(r'([^\s])§', r'\1\n\n§', text)  
    text = re.sub(r'(Рис\. \d+\.\d+)(\d)', r'\1\n\n\2', text)  
    text = re.sub(r'(\.\d+)([А-Я])', r'\1\n\n\2', text) 
    
    seen_tasks = set()
    lines = text.split('\n')
    unique_lines = []
    
    for line in lines:
        task_match = re.match(r'^(\d+\.\d+)', line.strip())
        if task_match:
            task_id = task_match.group(1)
            if task_id in seen_tasks:
                continue  
            seen_tasks.add(task_id)
        unique_lines.append(line)
    
    text = '\n'.join(unique_lines)
    
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()



client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

pdf = pymupdf.open("10-klas-matematika-merzljak-2018.pdf")

pages = []

for page in pdf:
    pix = page.get_pixmap(dpi=300)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    img_base64 = base64.b64encode(buffer.getvalue()).decode()

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": """Конвертуй цю сторінку математичного підручника українською в Markdown формат.

Правила:
- Inline формули: $x^2 + 2x - 8$
- Блокові формули: $$\\max_{[1;2]} (x^2 - 6x)$$
- Зберігай нумерацію завдань (1.10, 1.11 тощо)
- Зберігай структуру (підпункти 1), 2), 3))
- Математичні символи пиши LaTeX: \\ne, \\in, \\le
- Функції: f(x), min, max
- Без зайвих коментарів, тільки контент
"""
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{img_base64}"
                        }
                    }
                ]
            }
        ],
        max_tokens=8192
    )

    text = response.choices[0].message.content

    cleaned_text = clean_for_embeddings(text)

    pages.append(cleaned_text)


full_text = "".join(pages)

with open("10_klas.md", "w", encoding="utf-8") as f:
    f.write(full_text)



