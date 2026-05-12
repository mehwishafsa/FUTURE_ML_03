import re

# Try pdfplumber first (recommended), fall back to PyPDF2
try:
    import pdfplumber
    PDF_BACKEND = 'pdfplumber'
except ImportError:
    try:
        import PyPDF2
        PDF_BACKEND = 'pypdf2'
    except ImportError:
        PDF_BACKEND = None


# Section header keywords — used to split resume into labeled sections
SECTION_HEADERS = {
    'education':      ['education', 'academic background', 'qualification', 'degree', 'university'],
    'experience':     ['experience', 'work history', 'employment', 'professional background', 'work experience'],
    'skills':         ['skills', 'technical skills', 'competencies', 'technologies', 'tools', 'expertise'],
    'projects':       ['projects', 'portfolio', 'work samples', 'personal projects', 'academic projects'],
    'certifications': ['certifications', 'certificates', 'courses', 'training', 'awards'],
    'summary':        ['summary', 'profile', 'objective', 'about me', 'overview'],
}


class ResumeParser:
    """
    Extracts structured text from PDF resume files.

    Provides:
    - Full text extraction (for ML scoring)
    - Email extraction (for recruiter display)
    - Section identification (Education, Experience, Skills, etc.)
    """

    def extract_text(self, pdf_file) -> str:
        """
        Extract all text from a PDF file object.
        Returns a single string of all page content joined together.
        """
        text = ""

        if PDF_BACKEND == 'pdfplumber':
            try:
                with pdfplumber.open(pdf_file) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
            except Exception:
                text = ""

        elif PDF_BACKEND == 'pypdf2':
            try:
                reader = PyPDF2.PdfReader(pdf_file)
                for page in reader.pages:
                    text += (page.extract_text() or "") + "\n"
            except Exception:
                text = ""

        return text.strip()

    def extract_email(self, text: str) -> str:
        """
        Extract the first email address found in the resume text.
        Returns 'Not provided' if none found.
        """
        match = re.search(r'[\w.+-]+@[\w-]+\.[\w.]+', text)
        return match.group() if match else "Not provided"

    def extract_phone(self, text: str) -> str:
        """Extract phone number from resume text."""
        match = re.search(r'[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]', text)
        return match.group() if match else "Not provided"

    def extract_sections(self, text: str) -> dict:
        """
        Identify and split resume into labeled sections.

        Returns a dictionary with section names as keys and
        the associated text as values.
        """
        sections = {key: "" for key in SECTION_HEADERS}
        sections['other'] = ""

        lines = text.split('\n')
        current_section = 'other'

        for line in lines:
            line_stripped = line.strip()
            line_lower = line_stripped.lower()

            # Check if this line is a section header (short line matching keywords)
            matched_section = None
            if len(line_stripped) < 50:  # Headers are usually short
                for section, keywords in SECTION_HEADERS.items():
                    if any(kw in line_lower for kw in keywords):
                        matched_section = section
                        break

            if matched_section:
                current_section = matched_section
            else:
                if current_section in sections:
                    sections[current_section] += line + '\n'

        return sections
