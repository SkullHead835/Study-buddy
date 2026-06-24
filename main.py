import os
import json
from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv

try:
    import openai
    OPENAI_PACKAGE_AVAILABLE = True
except Exception:
    openai = None
    OPENAI_PACKAGE_AVAILABLE = False

load_dotenv()

app = Flask(__name__, static_folder='static')

# Read configuration from environment
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

# Enable OpenAI only if the package is importable and an API key is set
if OPENAI_PACKAGE_AVAILABLE and OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY
    USE_OPENAI = True
else:
    USE_OPENAI = False


@app.route('/')
def index():
    return send_from_directory('static', 'index.html')


@app.route('/generate', methods=['POST'])
def generate_study_kit():
    data = request.get_json() or {}
    text = data.get('text', '')
    if not text.strip():
        return jsonify({'detail': 'Text material cannot be empty'}), 400

    prompt = f"""
    Act as an expert educator. Based on the following study material, generate a JSON object.
    The JSON object MUST follow this exact schema:
    {{
        "flashcards": [
            {{"concept": "Name of concept", "definition": "Clear explanation"}}
        ],
        "test": [
            {{
                "id": 1,
                "question": "Multiple choice question?",
                "options": ["Option A", "Option B", "Option C"],
                "answer": "Exact matching option"
            }}
        ]
    }}

    Material:
    {text}
    """

    try:
        if not USE_OPENAI:
            sentences = [s.strip() for s in text.split('.') if s.strip()][:6]
            flashcards = []
            for i, s in enumerate(sentences, start=1):
                flashcards.append({"concept": f"Concept {i}", "definition": s})

            test = []
            for i, s in enumerate(sentences[:4], start=1):
                test.append({
                    "id": i,
                    "question": f"What is the gist of: '{s[:60]}...'?",
                    "options": [s, "Something else", "Not sure"],
                    "answer": s
                })

            return jsonify({"flashcards": flashcards, "test": test})

        messages = [
            {"role": "system", "content": "You are a helpful assistant designed to output JSON following the schema exactly."},
            {"role": "user", "content": prompt}
        ]

        response = openai.ChatCompletion.create(
            model=OPENAI_MODEL,
            messages=messages,
            temperature=0.2,
            max_tokens=1000,
        )

        content = None
        if isinstance(response, dict):
            content = response.get('choices', [])[0].get('message', {}).get('content')
        else:
            try:
                content = response.choices[0].message.content
            except Exception:
                content = None

        if content is None:
            return jsonify({'detail': 'No content returned from OpenAI'}), 502

        if isinstance(content, dict):
            result_data = content
        else:
            try:
                result_data = json.loads(content)
            except Exception as parse_err:
                return jsonify({'detail': f'Unable to parse model output as JSON: {parse_err}'}), 502

        return jsonify(result_data)

    except Exception as e:
        return jsonify({'detail': str(e)}), 500


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8000, debug=True)
