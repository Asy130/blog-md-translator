import os
import json
from pathlib import Path
from googletrans import Translator

CACHE_DIR = Path("/app/cache/translations")
CACHE_DIR.mkdir(parents=True, exist_ok=True)

translator = Translator()

def split_text(text, max_length=4000):
    parts = []
    start = 0
    while start < len(text):
        end = start + max_length
        if end < len(text):
            split_point = text.rfind(' ', start, end)
            if split_point == -1:
                split_point = end
            else:
                split_point += 1
        else:
            split_point = len(text)
        parts.append(text[start:split_point])
        start = split_point
    return parts

def translate_md(md_content: str, source_path: Path) -> str:
    cache_file = CACHE_DIR / f"{source_path.stem}.json"
    
    if cache_file.exists():
        print(f"[CACHE] Using cached: {source_path.name}")
        return json.loads(cache_file.read_text(encoding="utf-8"))["translated"]

    print(f"[GOOGLE] Translating: {source_path.name}")

    blocks = []
    current = ""
    in_code = False
    for line in md_content.split("\n"):
        if line.strip().startswith("```"):
            if in_code:
                blocks.append(("code", current))
                current = ""
            else:
                if current.strip():
                    blocks.append(("text", current))
                current = line + "\n"
            in_code = not in_code
        elif in_code:
            current += line + "\n"
        else:
            current += line + "\n"
    if current.strip():
        blocks.append(("text" if not in_code else "code", current))

    translated = []
    for typ, content in blocks:
        if typ == "code":
            translated.append(content)
            continue
        
        try:
            parts = split_text(content, 4000)
            translated_parts = []
            for i, part in enumerate(parts):
                print(f"[GOOGLE] Translating part {i+1}/{len(parts)}...")
                result = translator.translate(part, src='en', dest='ru').text
                translated_parts.append(result)
                print(f"[GOOGLE] SUCCESS part {i+1}")
            translated.append("".join(translated_parts))
        except Exception as e:
            print(f"[GOOGLE] ERROR: {e}")
            translated.append(content)

    result = "".join(translated)
    cache_file.write_text(json.dumps({"translated": result}, ensure_ascii=False), encoding="utf-8")
    print(f"[CACHE] Saved: {source_path.name}")
    return result
