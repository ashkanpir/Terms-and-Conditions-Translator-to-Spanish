import os
import re
import logging
from deep_translator import GoogleTranslator
from bs4 import BeautifulSoup
from tqdm import tqdm

# Configuration
BASE_DIR = "/Users/ashkanpirme.com/Desktop/Realm"
SUBDIRS = [
    "Maxi/Common/TermsAndConditions.ContentSection/neutral",
    "Mobilbahis/Common/TermsAndConditions.ContentSection/neutral",
    "Metro/Common/TermsAndConditions.ContentSection/neutral"
]
HOME_DIR = os.path.expanduser("~")
OUTPUT_DIR = os.path.join(HOME_DIR, "Translated_Files/Realm")
LOG_DIR = os.path.join(HOME_DIR, "logs")
TARGET_LANGUAGE = "es"  # Spanish

# Ensure directories exist
os.makedirs(LOG_DIR, exist_ok=True)

# General Logging setup (INFO level)
logging.basicConfig(
    filename=os.path.join(LOG_DIR, "translation_log.txt"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Detailed Logging setup (DEBUG level)
detailed_logger = logging.getLogger("detailed_logger")
detailed_handler = logging.FileHandler(os.path.join(LOG_DIR, "detailed_translation_log.txt"))
detailed_handler.setLevel(logging.DEBUG)
detailed_formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
detailed_handler.setFormatter(detailed_formatter)
detailed_logger.addHandler(detailed_handler)
detailed_logger.setLevel(logging.DEBUG)

class HTMLProcessor:
    @staticmethod
    def translate_html(html_content, target_lang):
        """Recursively translates visible text inside HTML while preserving structure and placeholders."""
        soup = BeautifulSoup(html_content, "html.parser")

        def translate_tag(tag):
            if tag.string and tag.string.strip():
                try:
                    detailed_logger.debug(f"Translating HTML tag content: {tag.string.strip()}")
                    translated_text = TranslationProcessor.extract_and_translate(tag.string.strip(), target_lang)
                    if translated_text:
                        tag.string.replace_with(translated_text)
                        detailed_logger.debug(f"Translated HTML tag content: {translated_text}")
                except Exception as e:
                    logging.error(f"HTML Translation failed: {str(e)}")
                    detailed_logger.error(f"HTML Translation failed: {str(e)}")
                    return tag
            return tag

        for tag in soup.find_all():
            translate_tag(tag)

        return str(soup)

class TranslationProcessor:
    BRACKET_PATTERNS = [
        r'\[.*?\]',  # Square brackets: [example]
        r'\{.*?\}',  # Curly braces: {example}
        r'\(.*?\)',  # Parentheses: (example)
        r'\<.*?\>'  # Angle brackets: <example>
    ]

    def __init__(self, file_path, output_dir):
        self.file_path = file_path
        self.output_dir = output_dir
        self.lines = self.load_file()
        logging.info(f"Loaded file: {file_path} with {len(self.lines)} lines.")
        detailed_logger.debug(f"Loaded file: {file_path} with {len(self.lines)} lines.")
        self.start_translation = False

    def load_file(self):
        with open(self.file_path, "r", encoding="utf-8") as f:
            return f.readlines()

    @staticmethod
    def extract_and_translate(text, target_lang):
        """Extracts translatable text while preserving placeholders and tags."""
        pattern = r'(\[.*?\]|\{.*?\}|\(.*?\)|\<.*?\>)'

        parts = re.split(pattern, text)
        translated_parts = []

        detailed_logger.debug(f"Extracted parts: {parts}")

        for part in parts:
            if re.match(pattern, part):
                detailed_logger.debug(f"Skipping placeholder: {part}")
                translated_parts.append(part)
            else:
                if part.strip():  # Check if the part is not empty
                    try:
                        detailed_logger.debug(f"Translating part: {part}")
                        translated_text = GoogleTranslator(source="en", target=target_lang).translate(part)
                        translated_parts.append(translated_text if translated_text else part)
                        detailed_logger.debug(f"Translated part: {translated_text}")
                    except Exception as e:
                        logging.error(f"Translation failed: {str(e)}")
                        detailed_logger.error(f"Translation failed for part '{part}': {str(e)}")
                        translated_parts.append(part)
                else:
                    translated_parts.append(part)

        translated_parts = [str(part) for part in translated_parts]

        return ''.join(translated_parts)

    def translate_line(self, line):
        if not self.start_translation:
            if "# (Translate after this point)" in line:
                self.start_translation = True
            return line

        detailed_logger.debug(f"Translating line: {line}")

        if line.startswith("Title;") or line.startswith("Body;"):
            key, text = line.split(";", 1)
            translated_text = self.translate_text(text.strip())
            return f"{key};{translated_text}\n"

        elif ";" in line:
            key, text = line.split(";", 1)
            if "<" in text and ">" in text:
                translated_text = HTMLProcessor.translate_html(text.strip(), TARGET_LANGUAGE)
            else:
                translated_text = self.translate_text(text.strip())
            return f"{key};{translated_text}\n"

        elif line.strip():
            translated_text = self.translate_text(line.strip())
            return (translated_text or line.strip()) + "\n"

        return line

    def process(self):
        output_file_path = os.path.join(self.output_dir, os.path.relpath(self.file_path, BASE_DIR))
        os.makedirs(os.path.dirname(output_file_path), exist_ok=True)

        print(f"🚀 Translating {os.path.basename(self.file_path)} to Spanish...")
        logging.info(f"Starting translation: {self.file_path} -> Spanish")
        detailed_logger.debug(f"Starting translation: {self.file_path} -> Spanish")

        translated_lines = []
        for line in tqdm(self.lines, desc=f"Translating {os.path.basename(self.file_path)}"):
            translated_lines.append(self.translate_line(line))

        with open(output_file_path, "w", encoding="utf-8") as f:
            f.writelines(translated_lines)

        print(f"✅ Saved translated file to: {output_file_path}")
        logging.info(f"Finished translating {len(self.lines)} lines in {self.file_path}. Saved to {output_file_path}")
        detailed_logger.debug(f"Finished translating {len(self.lines)} lines in {self.file_path}. Saved to {output_file_path}")

    def translate_text(self, text):
        """Translates non-HTML text while preserving placeholders and tags."""
        return self.extract_and_translate(text, TARGET_LANGUAGE)


if __name__ == "__main__":
    for subdir in SUBDIRS:
        source_dir = os.path.join(BASE_DIR, subdir)
        for file_name in os.listdir(source_dir):
            if file_name.endswith(".txt"):
                file_path = os.path.join(source_dir, file_name)
                processor = TranslationProcessor(file_path, OUTPUT_DIR)
                processor.process()
                logging.info(f"Completed processing: {file_name}")
                detailed_logger.debug(f"Completed processing: {file_name}")
