from pathlib import Path


#Get answers.md

src = Path("10_klas.md")
dst = Path("answers.md")

start_marker = "Відповіді та вказівки до вправ"
end_marker = "Предметний покажчик"

text = src.read_text(encoding="utf-8")

start = text.find(start_marker)
if start == -1:
    raise ValueError("Start marker not found")

start += len(start_marker)

end = text.find(end_marker, start)
if end == -1:
    raise ValueError("End marker not found")

answers_text = text[start:end].strip()

dst.write_text(answers_text, encoding="utf-8")



#Get 10_klas_edited.md (without answers)

src = Path("10_klas.md")
dst = Path("10_klas_edited.md")

start_marker = "Функції, їхні властивості та графіки"
end_marker = "Відповіді та вказівки до вправ"

text = src.read_text(encoding="utf-8")

start = text.find(start_marker)
if start == -1:
    raise ValueError("Start marker not found")

start += len(start_marker)

end = text.find(end_marker, start)
if end == -1:
    raise ValueError("End marker not found")

cropped = text[start:end].strip()

dst.write_text(cropped, encoding="utf-8")