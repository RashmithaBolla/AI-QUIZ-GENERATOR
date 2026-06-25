"""
PPT Parser Module
Extracts text content from PowerPoint (.pptx) files using python-pptx.
Returns slide count, word count, and a unified text body for AI processing.
"""

from pptx import Presentation
import os


def extract_text_from_ppt(file_path):
    """
    Extract all text content from a PowerPoint file.

    Args:
        file_path (str): Path to the .pptx file

    Returns:
        dict: {
            "slide_count": int,
            "word_count": int,
            "text": str (combined text from all slides)
        }

    Raises:
        ValueError: If file is invalid or empty
        Exception: For other parsing errors
    """
    if not os.path.exists(file_path):
        raise ValueError(f"File not found: {file_path}")

    if not file_path.lower().endswith('.pptx'):
        raise ValueError("Invalid file format. Only .pptx files are supported.")

    try:
        # Load the presentation
        prs = Presentation(file_path)

        slide_count = len(prs.slides)

        if slide_count == 0:
            raise ValueError("The uploaded PowerPoint file contains no slides.")

        extracted_text = []
        total_words = 0

        # Iterate through each slide
        for slide_num, slide in enumerate(prs.slides, start=1):
            slide_text_parts = []

            # Check if slide has a title
            if slide.shapes.title and slide.shapes.title.text.strip():
                slide_text_parts.append(f"Slide {slide_num} Title: {slide.shapes.title.text.strip()}")

            # Extract text from all shapes in the slide
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for paragraph in shape.text_frame.paragraphs:
                        paragraph_text = paragraph.text.strip()
                        if paragraph_text:
                            slide_text_parts.append(paragraph_text)

                # Extract text from tables
                if shape.has_table:
                    table = shape.table
                    for row in table.rows:
                        row_text = []
                        for cell in row.cells:
                            if cell.text.strip():
                                row_text.append(cell.text.strip())
                        if row_text:
                            slide_text_parts.append(" | ".join(row_text))

            # Join all text from this slide
            slide_text = " ".join(slide_text_parts)
            if slide_text.strip():
                extracted_text.append(slide_text)
                total_words += len(slide_text.split())

        combined_text = "\n\n".join(extracted_text)

        if not combined_text.strip():
            raise ValueError("No extractable text found in the PowerPoint file.")

        return {
            "slide_count": slide_count,
            "word_count": total_words,
            "text": combined_text
        }

    except ValueError as ve:
        raise ve
    except Exception as e:
        raise Exception(f"Failed to parse PowerPoint file: {str(e)}")


def get_text_preview(text, max_length=500):
    """
    Generate a preview of extracted text for display purposes.

    Args:
        text (str): The extracted text
        max_length (int): Maximum number of characters for preview

    Returns:
        str: Truncated preview text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."