import pdfplumber
import re

def pdf_to_text(path):
    cleaned_pages = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            thispage = page.extract_text()
            if thispage:
                lines = thispage.splitlines()
                cleaned_pages = lines[1:-2] # Remove the first and last lines (coming from the "print" of the browser, not from the PDF)
#                print(cleaned_pages)



#                lines = thispage.split('\n')
#                # Remove the part added by the browser (artificial):
#                pattern = re.compile(r'file:///home/martillu/Projectes/')
#                # Keep lines that DON'T match the pattern
#                filtered_lines = [line for line in lines if not pattern.search(line)]
#                cleaned_pages.append('\n'.join(filtered_lines))

    #print("\n\nFiltered\n")
    #print(cleaned_pages)
    return "\n".join(cleaned_pages)
#    return cleaned_pages

# IF it is "main":
if __name__ == "__main__":
    pdfpath = "invoice2.pdf"  # path to invoice's PDF
    text = pdf_to_text(pdfpath)
    print(text)
