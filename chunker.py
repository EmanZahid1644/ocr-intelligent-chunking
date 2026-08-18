import re


def semantic_chunk(text):

    # Split text wherever a likely heading appears
    sections = re.split(
        r"\n(?=[A-Z][A-Z\s\-:&]{3,}$)",
        text
    )

    chunks = []

    for section in sections:

        section = section.strip()

        if not section:
            continue

        chunks.append(section)

    return chunks