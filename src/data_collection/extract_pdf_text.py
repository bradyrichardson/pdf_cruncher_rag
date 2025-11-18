import pymupdf as fitz

from utils.helpers import chunks

class TextExtractor:
  is_test = False

  def __init__(self, is_test):
    self.is_test = is_test
  
  def extract_text(self, file_path):
    doc = fitz.open(file_path)
    
    current_page = 0
    max_pages = 10 # optionally restrict the number of pages we extract text from
    pages = []

    for page in doc:
      if self.is_test and current_page >= max_pages:
        break
      page_text = page.get_text()
      pages.append(page_text[0:len(page_text) // 2])
      pages.append(page_text[len(page_text) // 2:])
      current_page += 1

    chunked_text_with_metadata = []

    for i, page in enumerate(pages):
      chunked_text_with_metadata.append({'_id': f'page-{i+1}', 'chunk_text': page})

    return chunked_text_with_metadata