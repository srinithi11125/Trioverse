# text_extractor.py
import PyPDF2
import docx
import os

class TextExtractor:
    def __init__(self):
        self.supported_formats = ['.txt', '.pdf', '.docx']
    
    def extract_text(self, file_path):
        """Extract text from different file types"""
        print(f"📖 Extracting text from {file_path}")
        
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == '.txt':
            return self.extract_from_txt(file_path)
        elif file_extension == '.pdf':
            return self.extract_from_pdf(file_path)
        elif file_extension == '.docx':
            return self.extract_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
    
    def extract_from_txt(self, file_path):
        """Extract text from .txt file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as file:
                return file.read()
    
    def extract_from_pdf(self, file_path):
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                print(f"📄 PDF has {len(pdf_reader.pages)} pages")
                
                for page_num, page in enumerate(pdf_reader.pages):
                    print(f"Processing page {page_num + 1}...")
                    text += page.extract_text() + "\n"
                    
            return text
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")
    
    def extract_from_docx(self, file_path):
        """Extract text from Word document"""
        try:
            doc = docx.Document(file_path)
            text = ""
            
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
                
            return text
        except Exception as e:
            raise Exception(f"Error reading DOCX: {str(e)}")

# Test the extractor
if __name__ == "__main__":
    extractor = TextExtractor()
    
    # Test with a simple text file
    test_text = "This is a test book.\n\nChapter 1\n'Hello,' said John.\n\nThe story continues..."
    
    with open("test_book.txt", "w") as f:
        f.write(test_text)
    
    extracted = extractor.extract_text("test_book.txt")
    print("Extracted text:")
    print(extracted[:200])
