from reportlab.pdfgen import canvas
from docx import Document
import os

def create_pdf(filename, pages=1, content="Test Resume Content"):
    c = canvas.Canvas(filename)
    for i in range(pages):
        c.drawString(100, 750, f"Page {i+1}")
        c.drawString(100, 730, content)
        if i < pages - 1:
            c.showPage()
    c.save()

def create_docx(filename, content="Test Resume Content"):
    doc = Document()
    doc.add_heading('John Doe', 0)
    doc.add_paragraph(content)
    doc.save(filename)

def create_dummy(filename, content=""):
    with open(filename, "w") as f:
        f.write(content)

scratch_dir = "c:\\Users\\asus\\.gemini\\antigravity\\brain\\ba7e578c-e1c1-43bd-b304-c5cb3e72ba8a\\scratch"
if not os.path.exists(scratch_dir):
    os.makedirs(scratch_dir)

os.chdir(scratch_dir)

create_pdf("small_resume.pdf", pages=1, content="John Doe\nEmail: john@example.com\nExperience: Senior Developer at Tech Corp")
create_pdf("large_resume.pdf", pages=3, content="Detailed history of work experience and projects across multiple years.")
create_pdf("simple_text.pdf", pages=1, content="Just some simple text for parsing.")
create_docx("modern_resume.docx", content="Professional modern resume for Jane Smith. Lead Engineer.")
create_dummy("unsupported.txt", content="This is a text file.")
create_dummy("image.png", content="not matching image content but extension is png")
create_dummy("empty.pdf", content="")

print(f"Test files generated in {scratch_dir}")
