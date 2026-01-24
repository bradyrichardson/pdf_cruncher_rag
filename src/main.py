import asyncio
import sys
from data_collection.extract_pdf_text import TextExtractor
from src.data_collection.database import Database
from dotenv import load_dotenv
from ollama import chat
from ollama import ChatResponse


VECTOR_DB_TYPE='pinecone'

### COMMAND LINE TOOL ###
async def main(file_path, is_test, is_upload):
    load_dotenv()
    db = await Database.get_database(VECTOR_DB_TYPE)

    if is_upload:
        text_extractor = TextExtractor(is_test)
        chunked_text = text_extractor.extract_text(file_path)
        await db.upload_text_data(chunked_text)

    response = "What would you like to ask?\n"

    while True:
        prompt = input(response)

        rag_responses = await db.search_database(response)
        rag_text = [hit['fields']['chunk_text'] for hit in rag_responses]
        
        chat_response: ChatResponse = chat(model='gemma3:12b', messages=[
        {
            'role': 'user',
            'content': f'use the following as context when answering the question: {"; ".join(rag_text)}. Additionally, ask the user if they have another question after you have responded. If you do not know, say that you do not know.',
        },
        {
            'role': 'user',
            'content': prompt,
        },
        ])

        response = chat_response.message.content + '\n'


if __name__ == "__main__":
    try:
        file_path = sys.argv[1]
    except:
        raise Exception("No file path provided")
    try:
        is_test = sys.argv[2]
        print("Running in test mode.")
    except:
        is_test = False
        print("Running in production mode.")

    asyncio.run(main(file_path, is_test, is_upload=False)) # set upload to false by default...could make this an arg
