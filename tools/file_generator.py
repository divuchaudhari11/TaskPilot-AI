
from pathlib import Path


OUTPUT_DIR = Path("generated_files")


def generate_text_file(filename: str, content: str) -> str:
    """Generate and save a text file."""

    try:
        OUTPUT_DIR.mkdir(exist_ok=True)

        safe_name = Path(filename).name

        if not safe_name:
            return "Error: Invalid filename."

        if not safe_name.lower().endswith(".txt"):
            safe_name += ".txt"

        file_path = OUTPUT_DIR / safe_name
        file_path.write_text(content, encoding="utf-8")

        return f"File generated successfully: {file_path}"

    except OSError as error:
        return f"File generation failed: {error}"
