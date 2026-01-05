# Document Q&A Chatbot

A beginner-friendly AI project that lets you upload documents and ask questions about them using Claude API.

## What You'll Learn

- Python basics (if coming from PHP)
- Working with LLM APIs
- RAG (Retrieval-Augmented Generation) concepts
- Building web interfaces with Flask

## Project Structure

```
document-qa-chatbot/
├── app.py              # Main Flask application
├── document_processor.py   # Document handling logic
├── llm_service.py      # Claude API integration
├── requirements.txt    # Python dependencies
├── templates/
│   └── index.html      # Web interface
├── uploads/            # Uploaded documents folder
└── README.md           # This file
```

## Prerequisites

1. **Python 3.9+** installed on your computer
2. **Anthropic API Key** - Get one at https://console.anthropic.com/

## Step-by-Step Setup Guide

### Step 1: Install Python

If you don't have Python installed:

**Windows:**
- Download from https://www.python.org/downloads/
- Run installer, CHECK "Add Python to PATH"

**Mac:**
```bash
brew install python
```

**Linux (Ubuntu):**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

### Step 2: Create Project Folder

```bash
mkdir document-qa-chatbot
cd document-qa-chatbot
```

### Step 3: Create Virtual Environment

A virtual environment keeps your project dependencies isolated (similar to how Composer works in PHP).

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
# On Mac/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

You'll see `(venv)` in your terminal when activated.

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Set Your API Key

**Mac/Linux:**
```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

**Windows (Command Prompt):**
```cmd
set ANTHROPIC_API_KEY=your-api-key-here
```

**Windows (PowerShell):**
```powershell
$env:ANTHROPIC_API_KEY="your-api-key-here"
```

### Step 6: Run the Application

```bash
python app.py
```

Open your browser and go to: http://localhost:5000

## How It Works (Concepts Explained)

### 1. Document Processing
When you upload a document, we:
- Read the text content
- Split it into smaller chunks (because LLMs have token limits)
- Store these chunks for later retrieval

### 2. RAG (Retrieval-Augmented Generation)
When you ask a question:
1. We search for relevant chunks from your document
2. We send those chunks + your question to Claude
3. Claude generates an answer based on the document content

This is a simplified RAG. Production systems use vector databases for better search.

### 3. LLM API Integration
We use the Anthropic Python SDK to communicate with Claude:
- Send messages (your question + document context)
- Receive responses (Claude's answer)

## Code Walkthrough

### app.py - The Web Server
This is like your PHP index.php - it handles HTTP requests:
- GET / → Show the upload form
- POST /upload → Handle file upload
- POST /ask → Handle questions

### document_processor.py - Document Logic
This handles:
- Reading uploaded files
- Splitting text into chunks
- Simple keyword-based search (for finding relevant chunks)

### llm_service.py - AI Integration
This connects to Claude API:
- Formats the prompt with document context
- Sends request to Claude
- Returns the response

## PHP to Python Quick Reference

| PHP | Python |
|-----|--------|
| `$variable = "value";` | `variable = "value"` |
| `echo $variable;` | `print(variable)` |
| `function name($param) {}` | `def name(param):` |
| `if ($condition) {}` | `if condition:` |
| `foreach ($arr as $item) {}` | `for item in arr:` |
| `$arr = array();` | `arr = []` |
| `$arr = array("key" => "value");` | `arr = {"key": "value"}` |
| `require 'file.php';` | `import module` or `from module import function` |
| `class MyClass {}` | `class MyClass:` |
| Comments: `// or /* */` | Comments: `# or """docstring"""` |

## Next Steps (After Completing This Project)

1. **Add Vector Search**: Replace keyword search with embeddings using `sentence-transformers`
2. **Support More File Types**: Add PDF support using `PyPDF2`
3. **Add Chat History**: Remember previous questions in the conversation
4. **Deploy to Cloud**: Put it on AWS, Google Cloud, or Heroku
5. **Add Authentication**: Protect your app with user login

## Troubleshooting

**"ModuleNotFoundError"**
→ Make sure your virtual environment is activated and you ran `pip install -r requirements.txt`

**"Invalid API Key"**
→ Check that your ANTHROPIC_API_KEY environment variable is set correctly

**"File upload failed"**
→ Make sure the `uploads/` folder exists and is writable

## Resources

- [Anthropic API Documentation](https://docs.anthropic.com/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Python Tutorial](https://docs.python.org/3/tutorial/)
- [RAG Explanation](https://docs.anthropic.com/en/docs/build-with-claude/retrieval-augmented-generation)

---

Good luck! This project is your first step into AI development. 🚀