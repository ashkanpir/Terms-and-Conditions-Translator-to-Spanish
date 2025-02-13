import os
import logging
from deep_translator import GoogleTranslator
from bs4 import BeautifulSoup
from tqdm import tqdm
"""
My files were relatively small. If run on larger files, API rate limits must be taken into consideration. 
"""
# Configuration
SOURCE_DIR = "Source Files Directory"
OUTPUT_DIR = "Spanish Files Directory(OUTPUT)"
LOG_DIR = "logs"
TARGET_LANGUAGE = "es"  # Spanish, change as needed. This serves as a key, some APIs will not recognise this. If so, you will have to write the full name, e.i. Spanish. Refer to your APIs documentation. 

# Ensure directories exist
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# Logging setup
logging.basicConfig(
    filename=os.path.join(LOG_DIR, "spanish_translation_log.txt"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class HTMLProcessor:
    @staticmethod
    def translate_html(html_content, target_lang):
        """Translates only the visible text inside HTML while preserving structure."""
        soup = BeautifulSoup(html_content, "html.parser")

        for tag in soup.find_all():
            if tag.string and tag.string.strip():  # Ensure we only translate actual text
                translated_text = GoogleTranslator(source="en", target=target_lang).translate(tag.string.strip())
                if translated_text:  # Prevent NoneType issues
                    tag.string.replace_with(translated_text)

        return str(soup)

class TranslationProcessor:
    def __init__(self, file_path, output_dir):
        self.file_path = file_path
        self.output_dir = output_dir
        self.lines = self.load_file()
        logging.info(f"Loaded file: {file_path} with {len(self.lines)} lines.")
        self.start_translation = False  # Flag to track when to start translating

    def load_file(self):
        """Read file and load lines into memory"""
        with open(self.file_path, "r", encoding="utf-8") as f:
            return f.readlines()

    def translate_text(self, text):
        """Translate text from English to Spanish while handling API failures"""
        try:
            translated = GoogleTranslator(source="en", target=TARGET_LANGUAGE).translate(text)
            return translated if translated else text  # Prevent NoneType errors
        except Exception as e:
            logging.error(f"Translation failed: {str(e)}")
            return text  # Return original text if translation fails

    def translate_line(self, line):
        """Process each line, ensuring 'Title;' and 'Body;' are preserved but translated."""
        if not self.start_translation:
            if "# (Translate after this point)" in line: # This was a unique feature of the files I had to translate. You may need another condition based on the structure of your files. You may remove the the second IF statement to translate everything. 
                self.start_translation = True  # Start translation from here
            return line  # Skip everything before this point

        if line.startswith("Title;") or line.startswith("Body;"): # This too was a unique requirement of this project. You can remove the IF statement and rework the logic if you have other requirements. 
            key, text = line.split(";", 1)
            translated_text = self.translate_text(text.strip())  # Translate only the part after ';'
            return f"{key};{translated_text}\n"

        elif ";" in line:  # Other lines with semicolons should also be translated
            key, text = line.split(";", 1)

            if "<" in text and ">" in text:  # Check if text contains HTML
                translated_text = HTMLProcessor.translate_html(text.strip(), TARGET_LANGUAGE)
            else:
                translated_text = self.translate_text(text.strip())

            return f"{key};{translated_text}\n"

        elif line.strip():  # Translate non-empty lines (like numbered paragraphs)
            translated_text = self.translate_text(line.strip())
            return (translated_text or line.strip()) + "\n"  # Prevent NoneType errors

        return line  # Preserve empty lines as they are

    def process(self):
        """Process file and save translated content"""
        output_file_path = os.path.join(self.output_dir, f"{os.path.basename(self.file_path).replace('.txt', '_es.txt')}")

        # Skip if already translated
        if os.path.exists(output_file_path):
            print(f"✅ Skipping {os.path.basename(self.file_path)}, translation already exists.")
            logging.info(f"Skipping {self.file_path}, translation file already exists: {output_file_path}")
            return

        print(f"🚀 Translating {os.path.basename(self.file_path)} to Spanish...")
        logging.info(f"Starting translation: {self.file_path} -> Spanish")

        translated_lines = []
        for line in tqdm(self.lines, desc=f"Translating {os.path.basename(self.file_path)}"):
            translated_lines.append(self.translate_line(line))

        # Write translated content
        with open(output_file_path, "w", encoding="utf-8") as f:
            f.writelines(translated_lines)

        print(f"✅ Saved translated file to: {output_file_path}")
        logging.info(f"Finished translating {len(self.lines)} lines in {self.file_path}. Saved to {output_file_path}")

if __name__ == "__main__":
    for file_name in os.listdir(SOURCE_DIR):
        if file_name.endswith(".txt"):
            file_path = os.path.join(SOURCE_DIR, file_name)
            processor = TranslationProcessor(file_path, OUTPUT_DIR)
            processor.process()
            logging.info(f"Completed processing: {file_name}")
