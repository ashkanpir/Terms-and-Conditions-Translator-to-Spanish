# HTML and Text File Translator

## Overview
This script translates text-based files and HTML content from English to Spanish while preserving formatting and structure. It is designed to process files in a specified directory, apply translations selectively, and store the translated outputs in a separate directory.

## Features
- Translates visible text within HTML while keeping the structure intact.
- Processes `.txt` files containing structured content with `Title;`, `Body;`, and other key-value pairs.
- Allows selective translation, skipping content before a specified marker (`# (Translate after this point)`).
- Handles API failures gracefully, logging errors without interrupting execution.
- Uses `deep_translator.GoogleTranslator` for reliable translation.
- Logs translation progress and errors for troubleshooting.

## File Structure
- **SOURCE_DIR**: Directory containing original text files for translation.
- **OUTPUT_DIR**: Directory where translated files are saved.
- **LOG_DIR**: Directory where translation logs are stored.

## Dependencies
Ensure you have the following Python libraries installed before running the script:

- `deep-translator`
- `beautifulsoup4`
- `tqdm`

You can install them using:
```bash
pip install deep-translator beautifulsoup4 tqdm
```

## Translation Process
1. Reads files from `SOURCE_DIR`.
2. Identifies the point from which translation should begin.
3. Translates key-value pairs while preserving structure.
4. Handles HTML content separately to maintain formatting.
5. Saves translated content to `OUTPUT_DIR`.
6. Logs progress and errors to `LOG_DIR`.

## Logging
Translation progress, errors, and skipped files are logged in `logs/spanish_translation_log.txt`.

## Usage Example
Simply place your text files in the `SOURCE_DIR`, run the script, and the translated files will appear in the `OUTPUT_DIR`. The script automatically skips files that have already been translated.

---
This script is designed for internal use and assumes appropriate directory paths are set. Ensure you configure `SOURCE_DIR` and `OUTPUT_DIR` correctly before execution.

