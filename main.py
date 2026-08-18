import os
import re
import json
import tkinter as tk
from tkinter import filedialog

import pytesseract
import cv2
import numpy as np

from PIL import Image
from pdf2image import convert_from_path


# ============================================================
# CONFIGURATION
# ============================================================

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

POPPLER_PATH = (
    r"C:\Users\HP\Downloads\Release-26.02.0-0"
    r"\poppler-26.02.0\Library\bin"
)

OUTPUT_FOLDER = "output"

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


# ============================================================
# FILE SELECTION
# ============================================================

def select_file():

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    file_path = filedialog.askopenfilename(
        title="Select PDF or Image File",
        filetypes=[
            (
                "Supported Files",
                "*.pdf *.png *.jpg *.jpeg *.bmp *.tiff *.webp"
            ),
            ("PDF Files", "*.pdf"),
            (
                "Image Files",
                "*.png *.jpg *.jpeg *.bmp *.tiff *.webp"
            ),
            ("All Files", "*.*")
        ]
    )

    root.destroy()

    return file_path


# ============================================================
# IMAGE PREPROCESSING
# ============================================================

def preprocess_image(image):

    image = np.array(image)

    # RGB/RGBA -> grayscale
    if len(image.shape) == 3:

        if image.shape[2] == 4:
            gray = cv2.cvtColor(
                image,
                cv2.COLOR_RGBA2GRAY
            )
        else:
            gray = cv2.cvtColor(
                image,
                cv2.COLOR_RGB2GRAY
            )

    else:

        gray = image

    # Upscale
    gray = cv2.resize(
        gray,
        None,
        fx=2,
        fy=2,
        interpolation=cv2.INTER_CUBIC
    )

    # Improve contrast
    gray = cv2.normalize(
        gray,
        None,
        0,
        255,
        cv2.NORM_MINMAX
    )

    # Light denoising
    gray = cv2.GaussianBlur(
        gray,
        (3, 3),
        0
    )

    # Adaptive threshold
    processed = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11
    )

    return processed


# ============================================================
# OCR
# ============================================================

def extract_text_from_image(image):

    processed_image = preprocess_image(image)

    text = pytesseract.image_to_string(
        processed_image,
        lang="eng",
        config="--oem 3 --psm 11"
    )

    return text


# ============================================================
# IMAGE PROCESSING
# ============================================================

def process_image(file_path):

    print("\nLoading image...")
    print("Running OCR...")

    image = Image.open(file_path)

    text = extract_text_from_image(image)

    return text


# ============================================================
# PDF PROCESSING
# ============================================================

def process_pdf(file_path):

    print("\nConverting PDF into pages...")

    pages = convert_from_path(
        file_path,
        poppler_path=POPPLER_PATH,
        dpi=300
    )

    print(
        f"Found {len(pages)} page(s)."
    )

    all_pages = []

    for page_number, page in enumerate(
        pages,
        start=1
    ):

        print(
            f"Running OCR on page {page_number}..."
        )

        page_text = extract_text_from_image(page)

        all_pages.append(
            f"PAGE {page_number}\n{page_text}"
        )

    return "\n\n".join(all_pages)


# ============================================================
# OCR CHARACTER NORMALIZATION
# ============================================================

def normalize_ocr_characters(line):

    replacements = {

        # Common OCR mistakes
        "ﬁ": "fi",
        "ﬂ": "fl",

        # Curly quotes
        "“": '"',
        "”": '"',
        "‘": "'",
        "’": "'",

        # Dashes
        "–": "-",
        "—": "-",

        # Common visual OCR errors
        "©": "",
        "®": "",
        "™": "",

    }

    for old, new in replacements.items():
        line = line.replace(old, new)

    return line


# ============================================================
# URL CLEANING
# ============================================================

def clean_urls(text):

    # OCR often creates spaces inside URLs.
    text = re.sub(
        r"https?\s*:\s*/\s*/",
        "https://",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"coursera\s*\.\s*org",
        "coursera.org",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"verify\s*/\s*",
        "verify/",
        text,
        flags=re.IGNORECASE
    )

    return text


# ============================================================
# LINE QUALITY CHECK
# ============================================================

def looks_like_garbage(line):

    stripped = line.strip()

    if not stripped:
        return True

    # Pure symbols
    if re.fullmatch(
        r"[^A-Za-z0-9@:/.,%&()\-+]+",
        stripped
    ):
        return True

    # Very short random OCR noise
    if len(stripped) <= 2:

        if not re.search(
            r"[A-Za-z0-9]",
            stripped
        ):
            return True

    # Lines containing only a few meaningless characters
    alphanumeric_count = len(
        re.findall(
            r"[A-Za-z0-9]",
            stripped
        )
    )

    if len(stripped) >= 5 and alphanumeric_count <= 1:
        return True

    return False


# ============================================================
# TEXT CLEANING
# ============================================================

def clean_text(text):

    text = text.replace(
        "\r\n",
        "\n"
    )

    text = text.replace(
        "\r",
        "\n"
    )

    # Remove page markers
    text = re.sub(
        r"(?im)^\s*page\s*\d+\s*$",
        "",
        text
    )

    lines = []

    for raw_line in text.split("\n"):

        line = raw_line.strip()

        if not line:
            continue

        line = normalize_ocr_characters(
            line
        )

        line = clean_urls(
            line
        )

        # Normalize spaces
        line = re.sub(
            r"[ \t]+",
            " ",
            line
        )

        # Remove spaces before punctuation
        line = re.sub(
            r"\s+([,.;:!?])",
            r"\1",
            line
        )

        # Fix common bullet OCR
        line = re.sub(
            r"^[e¢©®]\s+",
            "• ",
            line
        )

        if looks_like_garbage(line):
            continue

        lines.append(line)

    # Remove repeated consecutive lines
    final_lines = []

    previous = None

    for line in lines:

        normalized = line.lower().strip()

        if normalized == previous:
            continue

        final_lines.append(line)

        previous = normalized

    return "\n".join(
        final_lines
    ).strip()


# ============================================================
# HEADING DETECTION
# ============================================================

HEADING_KEYWORDS = {

    "career objective",
    "objective",
    "summary",
    "profile",
    "about",
    "about me",

    "work experience",
    "professional experience",
    "experience",
    "employment history",

    "technical skills",
    "skills",
    "core skills",

    "projects",
    "academic projects",

    "education",
    "academic background",

    "certifications",
    "certificates",
    "certification",

    "languages",

    "references",

    "contact",
    "contact information",
    "personal information",

    "achievements",
    "awards",

    "responsibilities",

    "course certificate",
    "certificate",
    "verification",
    "verification certificate",

    "course",
    "course completion",

    "issued by",
    "verify at"
}


def normalize_heading(line):

    normalized = re.sub(
        r"[^a-zA-Z ]",
        "",
        line
    )

    normalized = re.sub(
        r"\s+",
        " ",
        normalized
    )

    return normalized.lower().strip()


def is_heading(line):

    line = line.strip()

    if not line:
        return False

    normalized = normalize_heading(line)

    # Exact known heading
    if normalized in HEADING_KEYWORDS:
        return True

    # Avoid long sentences
    if len(line) > 70:
        return False

    words = line.split()

    if len(words) > 8:
        return False

    letters = [
        char
        for char in line
        if char.isalpha()
    ]

    if not letters:
        return False

    uppercase_letters = [
        char
        for char in letters
        if char.isupper()
    ]

    uppercase_ratio = (
        len(uppercase_letters)
        / len(letters)
    )

    # Strong uppercase heading
    if (
        uppercase_ratio >= 0.80
        and len(words) <= 6
    ):
        return True

    return False


# ============================================================
# NAME / TITLE DETECTION
# ============================================================

def is_probable_title(line):

    line = line.strip()

    if not line:
        return False

    if is_heading(line):
        return False

    if len(line) > 70:
        return False

    words = line.split()

    if len(words) < 1 or len(words) > 8:
        return False

    # Don't treat sentences as titles
    if re.search(
        r"[.!?]$",
        line
    ):
        return False

    # Common title indicators
    title_keywords = [
        "developer",
        "engineer",
        "analyst",
        "scientist",
        "manager",
        "designer",
        "student",
        "specialist",
        "consultant",
        "administrator"
    ]

    lower = line.lower()

    if any(
        keyword in lower
        for keyword in title_keywords
    ):
        return True

    return False


# ============================================================
# SEMANTIC CHUNKING
# ============================================================

def semantic_chunk(text):

    lines = [
        line.strip()
        for line in text.split("\n")
        if line.strip()
    ]

    chunks = []

    current_lines = []

    current_type = "paragraph"

    def save_current():

        nonlocal current_lines

        if not current_lines:
            return

        chunk_text = "\n".join(
            current_lines
        ).strip()

        if chunk_text:

            chunks.append(
                {
                    "type": current_type,
                    "text": chunk_text
                }
            )

        current_lines = []

    for line in lines:

        # ----------------------------------------------------
        # Heading
        # ----------------------------------------------------

        if is_heading(line):

            save_current()

            current_type = "section"

            current_lines = [
                line
            ]

            continue

        # ----------------------------------------------------
        # Title / Name
        # ----------------------------------------------------

        if not chunks and not current_lines:

            current_type = "title"

            current_lines = [
                line
            ]

            continue

        # ----------------------------------------------------
        # Contact line
        # ----------------------------------------------------

        if (
            "@" in line
            or re.search(
                r"\+?\d[\d\s\-()]{7,}",
                line
            )
        ):

            if current_lines:

                current_lines.append(
                    line
                )

            else:

                current_type = "contact"

                current_lines = [
                    line
                ]

            continue

        # ----------------------------------------------------
        # Bullet points
        # ----------------------------------------------------

        if line.startswith("•"):

            if not current_lines:

                current_type = "list"

            current_lines.append(
                line
            )

            continue

        # ----------------------------------------------------
        # Normal paragraph
        # ----------------------------------------------------

        current_lines.append(
            line
        )

    save_current()

    # --------------------------------------------------------
    # Merge tiny chunks with following chunks
    # --------------------------------------------------------

    merged = []

    for chunk in chunks:

        text_value = chunk["text"].strip()

        # Tiny meaningless chunk
        if (
            len(text_value) < 12
            and merged
        ):

            merged[-1]["text"] += (
                "\n" + text_value
            )

            continue

        merged.append(chunk)

    return merged


# ============================================================
# IMPROVE CHUNKS
# ============================================================

def improve_chunks(chunks):

    final_chunks = []

    for chunk in chunks:

        text = chunk["text"].strip()

        # Remove excessive blank lines
        text = re.sub(
            r"\n{3,}",
            "\n\n",
            text
        )

        # Remove accidental duplicate spaces
        text = re.sub(
            r"[ \t]+",
            " ",
            text
        )

        if len(text) < 3:
            continue

        final_chunks.append(
            {
                "type": chunk["type"],
                "text": text
            }
        )

    return final_chunks


# ============================================================
# SAVE JSON
# ============================================================

def save_json(
    file_path,
    chunks
):

    os.makedirs(
        OUTPUT_FOLDER,
        exist_ok=True
    )

    filename = os.path.basename(
        file_path
    )

    name = os.path.splitext(
        filename
    )[0]

    output_path = os.path.join(
        OUTPUT_FOLDER,
        f"{name}.json"
    )

    data = {

        "document": filename,

        "total_chunks": len(chunks),

        "chunks": []

    }

    for index, chunk in enumerate(
        chunks,
        start=1
    ):

        data["chunks"].append(
            {
                "chunk_id": index,
                "type": chunk["type"],
                "text": chunk["text"]
            }
        )

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    return output_path


# ============================================================
# PRINT CHUNKS
# ============================================================

def print_chunks(chunks):

    print()
    print("=" * 60)
    print(
        "SEMANTIC CHUNKS"
    )
    print("=" * 60)

    for index, chunk in enumerate(
        chunks,
        start=1
    ):

        print()

        print(
            f"--- CHUNK {index} "
            f"[{chunk['type'].upper()}] ---"
        )

        print(
            chunk["text"]
        )


# ============================================================
# MAIN PROGRAM
# ============================================================

def main():

    print()
    print("=" * 60)
    print(
        "      OCR & INTELLIGENT CHUNKING SYSTEM"
    )
    print("=" * 60)

    print()
    print(
        "Please select a PDF or image file..."
    )

    # --------------------------------------------------------
    # SELECT FILE
    # --------------------------------------------------------

    file_path = select_file()

    if not file_path:

        print()
        print(
            "No file selected."
        )

        return

    print()
    print(
        "Selected file:"
    )

    print(
        file_path
    )

    # --------------------------------------------------------
    # FILE TYPE
    # --------------------------------------------------------

    extension = os.path.splitext(
        file_path
    )[1].lower()

    # --------------------------------------------------------
    # OCR
    # --------------------------------------------------------

    try:

        if extension == ".pdf":

            raw_text = process_pdf(
                file_path
            )

        elif extension in {
            ".png",
            ".jpg",
            ".jpeg",
            ".bmp",
            ".tiff",
            ".webp"
        }:

            raw_text = process_image(
                file_path
            )

        else:

            print()
            print(
                f"Unsupported file type: {extension}"
            )

            return

    except Exception as error:

        print()
        print(
            "ERROR DURING OCR:"
        )

        print(
            error
        )

        return

    # --------------------------------------------------------
    # CHECK OCR
    # --------------------------------------------------------

    if not raw_text.strip():

        print()
        print(
            "No text could be extracted."
        )

        return

    # --------------------------------------------------------
    # CLEAN TEXT
    # --------------------------------------------------------

    cleaned_text = clean_text(
        raw_text
    )

    print()
    print("=" * 60)
    print(
        "CLEANED TEXT"
    )
    print("=" * 60)
    print()

    print(
        cleaned_text
    )

    # --------------------------------------------------------
    # SEMANTIC CHUNKING
    # --------------------------------------------------------

    chunks = semantic_chunk(
        cleaned_text
    )

    chunks = improve_chunks(
        chunks
    )

    # --------------------------------------------------------
    # DISPLAY CHUNKS
    # --------------------------------------------------------

    print_chunks(
        chunks
    )

    # --------------------------------------------------------
    # SAVE JSON
    # --------------------------------------------------------

    output_path = save_json(
        file_path,
        chunks
    )

    # --------------------------------------------------------
    # COMPLETE
    # --------------------------------------------------------

    print()
    print("=" * 60)
    print(
        "PROCESS COMPLETED"
    )
    print("=" * 60)

    print()

    print(
        f"Total chunks: {len(chunks)}"
    )

    print()

    print(
        "Output saved at:"
    )

    print(
        output_path
    )

    print()


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    main()