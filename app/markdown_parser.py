import re
import shutil
from pathlib import Path

def extract_images(md_content: str, md_path: Path, public_dir: Path):
    img_dir = public_dir / "images"
    img_dir.mkdir(exist_ok=True)

    def replacer(match):
        src = match.group(2)
        if src.startswith("http"):
            return match.group(0)
        img_path = (md_path.parent / src).resolve()
        if img_path.exists():
            dest = img_dir / img_path.name
            shutil.copy2(img_path, dest)
            return f"![](/images/{img_path.name})"
        return match.group(0)

    return re.sub(r'!\[(.*?)\]\((.*?)\)', replacer, md_content)
