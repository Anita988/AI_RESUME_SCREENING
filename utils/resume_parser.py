import docx2txt
import PyPDF2


def extract_text(filepath):

    text = ""

    if filepath.lower().endswith(".docx"):
        text = docx2txt.process(filepath)

    elif filepath.lower().endswith(".pdf"):

        with open(filepath,"rb") as file:

            reader = PyPDF2.PdfReader(file)

            for page in reader.pages:

                page_text = page.extract_text()

                if page_text:
                    text += page_text

    return text