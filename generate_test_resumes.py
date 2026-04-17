from docx import Document

def generate_test_files():
    # Generate DOCX
    print("Generating resume.docx...")
    doc = Document()
    doc.add_heading('John Doe', 0)
    doc.add_paragraph('Email: john.doe@example.com | Phone: 555-0123')
    doc.add_heading('Experience', level=1)
    doc.add_paragraph('Senior Software Engineer at Acme Corp (2020 - Present)')
    doc.add_paragraph('Led a team of 10 engineers to build a cloud platform.')
    doc.add_heading('Education', level=1)
    doc.add_paragraph('B.S. in Computer Science, Tech University (2016 - 2020)')
    doc.add_heading('Skills', level=1)
    doc.add_paragraph('Python, React, AWS, Docker')
    doc.save("resume.docx")

    print("Generating unsupported.txt...")
    with open("unsupported.txt", "w") as f:
        f.write("This is a plain text resume.")

    print("Test files generated successfully.")

if __name__ == "__main__":
    generate_test_files()
