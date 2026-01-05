"""
app.py - Main Flask Application

This is the entry point of your application, similar to index.php in PHP.
It handles HTTP routes and connects everything together.
"""

import os
import uuid
from flask import Flask, render_template, request, jsonify, session
from werkzeug.utils import secure_filename
from document_processor import DocumentProcessor
from llm_service import LLMService

# Initialize Flask app
# __name__ tells Flask where to find templates and static files
app = Flask(__name__)

# Secret key for session management (like PHP sessions)
app.secret_key = os.urandom(24)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'md', 'docx'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create uploads folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize our services
doc_processor = DocumentProcessor()
llm_service = LLMService()

# Server-side storage for document chunks
# In production, you'd use Redis or a database
# For learning purposes, this simple dictionary works fine
document_storage = {}


def allowed_file(filename):
    """Check if file extension is allowed (like PHP file validation)"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# Route: Home page
# In PHP, this would be like: if ($_SERVER['REQUEST_URI'] == '/') { ... }
@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')


# Route: Upload document
# In PHP: if ($_SERVER['REQUEST_METHOD'] == 'POST' && isset($_FILES['document'])) { ... }
@app.route('/upload', methods=['POST'])
def upload_document():
    """Handle document upload"""

    # Check if file was sent
    if 'document' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['document']

    # Check if file was selected
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    # Validate and save file
    if file and allowed_file(file.filename):
        # secure_filename prevents directory traversal attacks
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Process the document (read and chunk it)
        try:
            chunks = doc_processor.process_document(filepath)

            # Generate a unique session ID if not exists
            if 'user_id' not in session:
                session['user_id'] = str(uuid.uuid4())

            user_id = session['user_id']

            # Store chunks on server side (not in cookie)
            document_storage[user_id] = {
                'chunks': chunks,
                'document_name': filename
            }

            return jsonify({
                'success': True,
                'message': f'Document "{filename}" uploaded successfully!',
                'chunks_count': len(chunks)
            })

        except Exception as e:
            return jsonify({'error': f'Error processing document: {str(e)}'}), 500

    return jsonify({'error': 'File type not allowed. Use .txt, .md, or .docx'}), 400


# Route: Ask a question
@app.route('/ask', methods=['POST'])
def ask_question():
    """Handle question answering"""

    # Get JSON data from request
    data = request.get_json()

    if not data or 'question' not in data:
        return jsonify({'error': 'No question provided'}), 400

    question = data['question']

    # Check if we have a document loaded
    user_id = session.get('user_id')
    if not user_id or user_id not in document_storage:
        return jsonify({'error': 'Please upload a document first'}), 400

    user_data = document_storage[user_id]
    chunks = user_data['chunks']
    document_name = user_data['document_name']

    try:
        # Find relevant chunks based on the question
        relevant_chunks = doc_processor.find_relevant_chunks(question, chunks)

        # Get answer from Claude
        answer = llm_service.get_answer(question, relevant_chunks, document_name)

        return jsonify({
            'success': True,
            'answer': answer,
            'chunks_used': len(relevant_chunks)
        })

    except Exception as e:
        return jsonify({'error': f'Error getting answer: {str(e)}'}), 500


# Route: Clear document
@app.route('/clear', methods=['POST'])
def clear_document():
    """Clear the current document from storage"""
    user_id = session.get('user_id')
    if user_id and user_id in document_storage:
        del document_storage[user_id]
    return jsonify({'success': True, 'message': 'Document cleared'})


# Main entry point
if __name__ == '__main__':
    print("=" * 50)
    print("Document Q&A Chatbot")
    print("=" * 50)
    print("Open http://localhost:5000 in your browser")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)

    # Run the Flask development server
    # debug=True enables auto-reload when you change code
    app.run(debug=True, host='0.0.0.0', port=5000)