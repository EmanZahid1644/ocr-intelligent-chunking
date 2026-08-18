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

# Tesseract installation path
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Poppler installation path
POPPLER_PATH = r"C:\Users\HP\Downloads\Release-26.02.0-0\poppler-26.02.0\Library\bin"

# Output folder
OUTPUT_FOLDER = "output"


# ============================================================
# TESSERACT CONFIGURATION
# ============================================================

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


# ============================================================
# SELECT FILE
# ============================================================

def select_file():
    """
    Opens a file picker and allows the user
    to select a PDF or image.
    """

    root = tk.Tk()
    root.withdraw()

    file_path = filedialog.askopenfilename(
        title="Select a document",
        filetypes=[
            (
                "Supported Documents",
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
    """
    Prepares an image for better OCR accuracy.
    """

    # PIL image -> NumPy array
    image = np.array(image)

    # Handle grayscale images
    if len(image.shape) == 2:
        gray = image

    else:
        # RGB -> BGR
        image = cv2.cvtColor(
            image,
            cv2.COLOR_RGB2BGR
        )

        # BGR -> grayscale
        gray = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY
        )

    # Improve OCR using Otsu thresholding
    processed = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )[1]

    return processed


# ============================================================
# OCR FROM IMAGE
# ============================================================

def extract_text_from_image(image):
    """
    Runs Tesseract OCR on an image.
    """

    processed_image = preprocess_image(
        image
    )

    text = pytesseract.image_to_string(
        processed_image,
        lang="eng"
    )

    return text


# ============================================================
# PROCESS IMAGE FILE
# ============================================================

def process_image(file_path):
    """
    Processes PNG, JPG, JPEG, BMP, TIFF and WEBP files.
    """

    print("\nLoading image...")

    image = Image.open(
        file_path
    )

    print("Running Tesseract OCR...")

    text = extract_text_from_image(
        image
    )

    return text


# ============================================================
# PROCESS PDF FILE
# ============================================================

def process_pdf(file_path):
    """
    Converts each PDF page into an image
    and performs OCR on every page.
    """

    print("\nConverting PDF into pages...")

    pages = convert_from_path(
        file_path,
        poppler_path=POPPLER_PATH,
        dpi=300
    )

    print(
        f"Found {len(pages)} page(s)."
    )

    full_text = []

    for page_number, page in enumerate(
        pages,
        start=1
    ):

        print(
            f"Running OCR on page {page_number}..."
        )

        page_text = extract_text_from_image(
            page
        )

        # Keep page separation
        full_text.append(
            f"PAGE {page_number}\n{page_text}"
        )

    return "\n\n".join(
        full_text
    )


# ============================================================
# TEXT CLEANING
# ============================================================

def clean_text(text):
    """
    Cleans raw OCR output.
    """

    # Normalize line endings
    text = text.replace(
        "\r\n",
        "\n"
    )

    text = text.replace(
        "\r",
        "\n"
    )

    # Remove excessive spaces/tabs
    text = re.sub(
        r"[ \t]+",
        " ",
        text
    )

    # Remove spaces around newlines
    text = re.sub(
        r" *\n *",
        "\n",
        text
    )

    # Remove excessive blank lines
    text = re.sub(
        r"\n\s*\n\s*\n+",
        "\n\n",
        text
    )

    # Clean individual lines
    lines = []

    for line in text.split("\n"):

        line = line.strip()

        if line:
            lines.append(line)

    return "\n".join(
        lines
    ).strip()


# ============================================================
# HEADING DETECTION
# ============================================================

def is_heading(line):
    """
    Detects whether an OCR line is likely
    to be a document section heading.
    """

    line = line.strip()

    if not line:
        return False

    # Very long lines are unlikely to be headings
    if len(line) > 80:
        return False

    # Sentences ending with a period
    # are usually not headings
    if line.endswith("."):
        return False

    # Get alphabetic characters
    letters = [
        char
        for char in line
        if char.isalpha()
    ]

    if not letters:
        return False

    # Calculate uppercase ratio
    uppercase_letters = [
        char
        for char in letters
        if char.isupper()
    ]

    uppercase_ratio = (
        len(uppercase_letters)
        / len(letters)
    )

    # Example:
    # VERIFICATION CERTIFICATE
    # INTERNSHIP DETAILS
    if uppercase_ratio >= 0.75:
        return True

    # Common certificate/document headings
    heading_keywords = [
        "certificate",
        "verification",
        "internship",
        "details",
        "information",
        "experience",
        "education",
        "skills",
        "duration",
        "department",
        "authorization",
        "confirmation",
        "employment",
        "reference",
        "objective",
        "summary",
        "contact",
        "address",
        "qualification",
        "responsibilities"
    ]

    lower_line = line.lower()

    # Short lines containing heading keywords
    if len(line.split()) <= 8:

        for keyword in heading_keywords:

            if keyword in lower_line:
                return True

    return False


# ============================================================
# SEMANTIC CHUNKING
# ============================================================

def semantic_chunk(text):
    """
    Splits cleaned OCR text into logical chunks
    based on headings and document sections.
    """

    lines = text.split("\n")

    chunks = []

    current_chunk = []

    for line in lines:

        line = line.strip()

        if not line:
            continue

        # If heading detected,
        # start a new semantic section
        if is_heading(line):

            if current_chunk:

                chunks.append(
                    "\n".join(
                        current_chunk
                    ).strip()
                )

                current_chunk = []

            current_chunk.append(
                line
            )

        else:

            current_chunk.append(
                line
            )

    # Add remaining text
    if current_chunk:

        chunks.append(
            "\n".join(
                current_chunk
            ).strip()
        )

    # Remove empty chunks
    chunks = [
        chunk
        for chunk in chunks
        if chunk.strip()
    ]

    return chunks


# ============================================================
# SAVE JSON OUTPUT
# ============================================================

def save_json(file_path, chunks):
    """
    Saves processed document and chunks
    into a JSON file.
    """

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

        data["chunks"].append({
            "chunk_id": index,
            "text": chunk
        })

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
# MAIN PROGRAM
# ============================================================

def main():

    print()
    print("=" * 60)
    print("      OCR & INTELLIGENT CHUNKING SYSTEM")
    print("=" * 60)

    print()
    print(
        "Please select a PDF or image file..."
    )

    # --------------------------------------------------------
    # USER SELECTS FILE
    # --------------------------------------------------------

    file_path = select_file()

    if not file_path:

        print(
            "\nNo file selected."
        )

        return

    print()
    print(
        "Selected file:"
    )

    print(file_path)

    # --------------------------------------------------------
    # DETECT FILE TYPE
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

            print(
                f"\nUnsupported file type: {extension}"
            )

            return

    except Exception as error:

        print()
        print(
            "ERROR DURING OCR:"
        )

        print(error)

        return

    # --------------------------------------------------------
    # CHECK OCR RESULT
    # --------------------------------------------------------

    if not raw_text.strip():

        print()
        print(
            "No text could be extracted from the document."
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
    print("CLEANED TEXT")
    print("=" * 60)
    print()

    print(cleaned_text)

    # --------------------------------------------------------
    # SEMANTIC CHUNKING
    # --------------------------------------------------------

    chunks = semantic_chunk(
        cleaned_text
    )

    print()
    print("=" * 60)
    print("SEMANTIC CHUNKS")
    print("=" * 60)

    for index, chunk in enumerate(
        chunks,
        start=1
    ):

        print()
        print(
            f"--- CHUNK {index} ---"
        )

        print(chunk)

    # --------------------------------------------------------
    # SAVE JSON
    # --------------------------------------------------------

    output_path = save_json(
        file_path,
        chunks
    )

    print()
    print("=" * 60)
    print("PROCESS COMPLETED")
    print("=" * 60)

    print()
    print(
        f"Total chunks: {len(chunks)}"
    )

    print()
    print(
        f"Output saved at:"
    )

    print(
        output_path
    )

    print()


# ============================================================
# RUN PROGRAM
# ============================================================

if __name__ == "__main__":
    main()