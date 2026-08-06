# ============================================================
# file_reader.py
# This file handles reading text from PDF and DOCX resumes
# ============================================================

import fitz          # PyMuPDF — reads PDF files
import docx          # python-docx — reads DOCX files


def read_pdf(file) -> str:
    """
    Reads a PDF file and returns all the text inside it.
    
    file: a file-like object (uploaded via Streamlit)
    returns: plain text string
    """
    text = ""  # start with empty text

    # fitz.open() opens the PDF from bytes in memory
    pdf_document = fitz.open(stream=file.read(), filetype="pdf")

    # loop through every page in the PDF
    for page_number in range(len(pdf_document)):
        page = pdf_document[page_number]       # get one page
        text += page.get_text()                # extract text from that page

    pdf_document.close()  # always close after reading
    return text


def read_docx(file) -> str:
    """
    Reads a DOCX file and returns all the text inside it.
    
    file: a file-like object (uploaded via Streamlit)
    returns: plain text string
    """
    text = ""  # start with empty text

    # docx.Document() loads the Word document
    document = docx.Document(file)

    # paragraphs are blocks of text in a Word doc
    for paragraph in document.paragraphs:
        text += paragraph.text + "\n"  # add each paragraph + newline

    return text


def extract_text(file) -> str:
    """
    Decides whether the file is PDF or DOCX and calls the right reader.
    
    file: uploaded file from Streamlit
    returns: extracted text or error message
    """
    filename = file.name.lower()  # get file name in lowercase

    if filename.endswith(".pdf"):
        return read_pdf(file)

    elif filename.endswith(".docx"):
        return read_docx(file)

    else:
        # return an error message if format is not supported
        return "Unsupported file format. Please upload PDF or DOCX only."
