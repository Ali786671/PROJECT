import re

file_path = "frontend/data/translations.js"

with open(file_path, "r", encoding="utf-8") as f:
    text = f.read()

replacements = {
    '"AgroAI • AI Crop & Disease Advisory"': '"Agro • Smart Crop & Disease Advisory"',
    '"AgroAI • Smart Crop & Disease Advisory"': '"Agro • Smart Crop & Disease Advisory"',
    '"एग्रो-एआई •': '"एग्रो •',
    '"এগ্রো-এআই •': '"এগ্রো •',
    '"এগ্ৰো-এআই •': '"এগ্ৰো •',
    '"అగ్రో-ఏఐ •': '"అగ్రో •',
    '"ऍग्रो-एआय •': '"ऍग्रो •',
    '"அக்ரோ-ஏஐ •': '"அக்ரோ •',
    '"ایگرو-اے آئی •': '"ایگرو •',
    '"એગ્રો-એઆઈ •': '"એગ્રો •',
    '"ಅಗ್ರೋ-ಎಐ •': '"ಅಗ್ರೋ •',
    '"അഗ്രോ-എഐ •': '"അഗ്രോ •',
    '"ଏଗ୍ରୋ-ଏଆଇ •': '"ଏଗ୍ରୋ •',
    '"ਐਗਰੋ-ਏਆਈ •': '"ਐਗਰੋ •',
    '"AgroAI • ᱪᱟᱥ': '"Agro • ᱪᱟᱥ',
    '"ايگرو-اي آءِ •': '"ايگرو •',
}

count = 0
for old, new in replacements.items():
    if old in text:
        text = text.replace(old, new)
        count += 1

with open(file_path, "w", encoding="utf-8") as f:
    f.write(text)

print(f"Replaced {count} brandTitle patterns in {file_path}")
