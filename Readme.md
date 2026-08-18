# OCR & Intelligent Chunking System

An OCR-based document processing system that allows users to select a PDF or image file, extracts text using Tesseract OCR, cleans the extracted content, divides it into semantic chunks, and saves the final result as a JSON file.

---

## Features

- Supports PDF files
- Supports image files:
  - PNG
  - JPG
  - JPEG
  - BMP
  - TIFF
  - WEBP
- User can select the input file through a file-selection dialog
- Converts PDF pages into images using Poppler
- Extracts text using Tesseract OCR
- Performs image preprocessing using OpenCV
- Cleans OCR-generated text
- Detects document headings and sections
- Performs semantic chunking
- Saves processed output in JSON format
- Supports multi-page PDF documents
- Automatically creates the output directory

---

## Technologies Used

- Python
- Tesseract OCR
- PyTesseract
- OpenCV
- NumPy
- Pillow
- pdf2image
- Poppler
- Tkinter
- JSON

---

## Project Structure

```text
ocr chunking/
│
├── main.py
├── README.md
├── requirements.txt
│
├── input/
│   └── sample files
│
├── output/
│   └── generated JSON files
│
└── venv/
    └── Python virtual environment
```

---

## Requirements

Make sure the following are installed.

### Python

Python 3.x

### Tesseract OCR

Tesseract OCR must be installed on the system.

The project is currently configured to use:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

### Poppler

Poppler is required for converting PDF pages into images.

The project is currently configured to use:

```text
C:\Users\HP\Downloads\Release-26.02.0-0\poppler-26.02.0\Library\bin
```

---

## Python Dependencies

Install the required Python packages using:

```bash
pip install pytesseract pillow opencv-python pdf2image numpy
```

Or install them from the requirements file:

```bash
pip install -r requirements.txt
```

---

## Installation

### 1. Clone or Download the Project

Place the project in a directory such as:

```text
D:\ocr chunking
```

---

### 2. Create a Virtual Environment

Open Command Prompt or PowerShell inside the project folder:

```bash
python -m venv venv
```

---

### 3. Activate the Virtual Environment

On Windows:

```bash
venv\Scripts\activate
```

After activation, the terminal should show:

```text
(venv)
```

---

### 4. Install Dependencies

Run:

```bash
pip install pytesseract pillow opencv-python pdf2image numpy
```

---

## Configuration

The paths for Tesseract and Poppler are configured inside `main.py`.

### Tesseract

```python
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

### Poppler

```python
POPPLER_PATH = (
    r"C:\Users\HP\Downloads\Release-26.02.0-0"
    r"\poppler-26.02.0\Library\bin"
)
```

If Tesseract or Poppler is installed somewhere else, update these paths accordingly.

---

## How to Run

Activate the virtual environment:

```bash
venv\Scripts\activate
```

Then run:

```bash
python main.py
```

The program will display:

```text
============================================================
      OCR & INTELLIGENT CHUNKING SYSTEM
============================================================

Please select a PDF or image file...
```

A file-selection window will open.

The user can select any supported:

- PDF
- PNG
- JPG
- JPEG
- BMP
- TIFF
- WEBP

---

## Processing Workflow

The system follows the following workflow:

```text
User Selects File
       ↓
File Type Detection
       ↓
PDF / Image Processing
       ↓
Image Preprocessing
       ↓
Tesseract OCR
       ↓
Text Cleaning
       ↓
Heading Detection
       ↓
Semantic Chunking
       ↓
JSON Generation
```

---

## PDF Processing

When a PDF is selected:

1. The system detects the PDF file.
2. Poppler converts the PDF into individual pages.
3. Each page is processed separately.
4. OCR is performed on every page.
5. Extracted text from all pages is combined.
6. The combined text is cleaned.
7. Semantic chunks are generated.
8. The final result is saved as JSON.

Example:

```text
Converting PDF into pages...
Found 2 page(s).
Running OCR on page 1...
Running OCR on page 2...
```

---

## Image Processing

When an image is selected:

1. The image is loaded using Pillow.
2. The image is converted into an appropriate format.
3. OpenCV preprocessing is applied.
4. Tesseract OCR extracts the text.
5. The text is cleaned.
6. Semantic chunks are generated.
7. The result is saved as JSON.

---

## Image Preprocessing

OpenCV is used to improve OCR quality.

The preprocessing pipeline includes:

```text
Original Image
      ↓
Grayscale Conversion
      ↓
Upscaling
      ↓
Contrast Normalization
      ↓
Noise Reduction
      ↓
Adaptive Thresholding
      ↓
OCR
```

This preprocessing helps Tesseract recognize text more effectively from documents and scanned images.

---

## OCR

The system uses Tesseract OCR through PyTesseract.

The OCR configuration is:

```python
config="--oem 3 --psm 11"
```

`PSM 11` is useful for documents where text may be distributed across different areas of the page.

---

## Text Cleaning

After OCR, the extracted text is cleaned by:

- Removing unnecessary whitespace
- Normalizing line endings
- Removing excessive blank lines
- Fixing spaces around punctuation
- Removing page markers
- Removing isolated symbols
- Handling common OCR bullet corruption
- Removing extremely short garbage lines

---

## Semantic Chunking

The cleaned document is divided into meaningful sections based on detected headings.

Examples of recognized headings include:

```text
CAREER OBJECTIVE
WORK EXPERIENCE
TECHNICAL SKILLS
SKILLS
PROJECTS
EDUCATION
CERTIFICATIONS
CERTIFICATES
LANGUAGES
REFERENCES
ACHIEVEMENTS
```

For example, a CV may be divided into:

```text
CHUNK 1
Professional Information

CHUNK 2
Career Objective

CHUNK 3
Work Experience

CHUNK 4
Technical Skills

CHUNK 5
Projects

CHUNK 6
Education

CHUNK 7
Certifications

CHUNK 8
Languages
```

---

## JSON Output

Processed documents are automatically saved inside:

```text
output/
```

For example:

```text
output/Jahanzaib_Tayyab.json
```

The JSON structure is:

```json
{
    "document": "Jahanzaib_Tayyab.pdf",
    "total_chunks": 8,
    "chunks": [
        {
            "chunk_id": 1,
            "text": "..."
        },
        {
            "chunk_id": 2,
            "text": "..."
        }
    ]
}
```

---

## Example

### Input

```text
Jahanzaib_Tayyab.pdf
```

The system processes the PDF and generates:

```text
output/
└── Jahanzaib_Tayyab.json
```

Terminal output:

```text
============================================================
PROCESS COMPLETED
============================================================

Total chunks: 8

Output saved at:
output\Jahanzaib_Tayyab.json
```

---

## Supported File Types

| File Type | Supported |
|-----------|-----------|
| PDF | Yes |
| PNG | Yes |
| JPG | Yes |
| JPEG | Yes |
| BMP | Yes |
| TIFF | Yes |
| WEBP | Yes |

---

## Error Handling

The system handles common errors such as:

- No file selected
- Unsupported file type
- OCR failure
- Empty OCR result
- PDF conversion errors
- Missing Poppler configuration
- Missing Tesseract configuration

If an error occurs during OCR, the program displays the error message in the terminal.

---

## Output

The final output contains:

- Original document filename
- Number of generated chunks
- Extracted and cleaned text
- Chunk IDs
- Semantic document sections

The output is stored in machine-readable JSON format, making it suitable for further processing or integration with other applications.

---

## Testing

The system has been tested with different document types.

### CV PDF

Example:

```text
Jahanzaib_Tayyab.pdf
```

The system successfully:

- Converted a 2-page PDF
- Performed OCR on both pages
- Extracted text
- Cleaned the text
- Generated semantic chunks
- Saved the JSON output

### Certificate Image

Example:

```text
certificate.png
```

The system successfully:

- Loaded the image
- Performed OCR
- Cleaned the extracted text
- Generated semantic chunks
- Saved the JSON output

---

## Limitations

OCR accuracy depends on:

- Image quality
- Resolution
- Font style
- Document layout
- Text orientation
- Background noise
- Scan quality

Some characters may be incorrectly recognized by OCR, especially in stylized documents.

For example:

```text
AI  → Al
IoT → loT
S3  → $3
```

These are typical OCR recognition errors and may occur depending on the source document.

---

## Future Improvements

Possible future improvements include:

- Better OCR correction
- Table detection
- Improved document layout analysis
- More advanced semantic chunking
- Automatic document type detection
- Resume/CV structured extraction
- Named Entity Recognition
- Confidence scoring
- Multi-language OCR
- Vector database integration
- Embedding-based chunking
- Retrieval-Augmented Generation (RAG) integration
- Web-based user interface

---

## Author

Developed as an OCR and intelligent document chunking project using Python.

---

## License

This project is intended for educational and development purposes.
