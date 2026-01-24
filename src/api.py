from flask import Flask, jsonify, request
from flask_cors import CORS
import asyncio
from ollama import ChatResponse, chat
from src.data_collection.database import Database

app = Flask(__name__)
CORS(app)  # Allow all origins

VECTOR_DB_TYPE = 'pinecone'

@app.route('/message', methods=['POST'])
async def get_chat_response():
    data = request.get_json()
    prompt = data.get('prompt', '')

    db = await Database.get_database(VECTOR_DB_TYPE)
    rag_responses = await db.search_database(prompt)
    rag_text = [hit['fields']['chunk_text'] for hit in rag_responses]

    chat_response: ChatResponse = chat(
        model='gemma3:12b',
        messages=[
            {
                'role': 'user',
                'content': f'use the following as context: {"; ".join(rag_text)}. Ask if they have another question.',
            },
            {
                'role': 'user',
                'content': prompt,
            },
        ]
    )

    print(chat_response)

    response_text = chat_response.message.content + '\n'

    print('RESPONSE', response_text)

    return jsonify({"content": response_text, "role": "system"}), 200

if __name__ == '__main__':
    app.run(debug=True)
