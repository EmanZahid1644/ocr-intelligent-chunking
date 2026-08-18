import re


def clean_text(text):
    # Remove extra spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Remove spaces at the beginning/end of lines
    lines = [line.strip() for line in text.splitlines()]

    # Remove completely empty lines temporarily
    lines = [line for line in lines if line]

    # Join lines that belong to the same paragraph
    cleaned_lines = []

    for line in lines:
        if cleaned_lines:
            cleaned_lines[-1] += " " + line
        else:
            cleaned_lines.append(line)

    return "\n\n".join(cleaned_lines)