# DocMind Feature Guide

## 🚀 Core Features

### Document Indexing
DocMind supports indexing multiple document formats:

- **Plain Text (.txt)** - Simple and straightforward parsing
- **Markdown (.md)** - With title extraction and code block handling
- **JSON (.json)** - Smart dictionary and array parsing
- **PDF (.pdf)** - Requires optional pdfplumber dependency

### Search Capabilities

#### TF-IDF Vector Index
DocMind uses a lightweight TF-IDF (Term Frequency-Inverse Document Frequency) based vector index for similarity search. This approach:

- Requires no external ML libraries
- Works completely offline
- Provides fast and accurate results
- Supports Chinese and English text

#### Chunking Strategy
Documents are split into overlapping chunks for better retrieval:

- Default chunk size: 500 characters
- Default overlap: 50 characters
- Respects sentence boundaries when possible

### Q&A Engine

The Q&A engine can work in two modes:

1. **Local Mode** - Returns relevant document excerpts (no LLM required)
2. **LLM Mode** - Generates answers using OpenAI or Anthropic APIs (optional)

## 📖 Usage Examples

### Basic Usage

```bash
# Add a single file
docmind add report.pdf

# Add a directory
docmind add ./documents --recursive

# Ask a question
docmind ask "What are the main findings?"

# List indexed documents
docmind list

# Show statistics
docmind stats
```

### Interactive Mode

```bash
docmind interactive
```

This starts an interactive session where you can ask multiple questions.

## ⚙️ Configuration

DocMind can be configured via command-line options:

- `--index-dir` - Specify custom index storage location
- `-n, --max-results` - Maximum search results to return

## 🔧 Advanced Features

### Custom Chunk Size

You can modify chunk size in the code:

```python
from docmind import Config, DocumentManager

config = Config(
    chunk_size=1000,  # Larger chunks
    chunk_overlap=100
)
manager = DocumentManager(config)
```

### LLM Integration

To enable LLM-powered answers:

```bash
# Install with LLM support
pip install docmind[llm]

# Set API key
export OPENAI_API_KEY=your-key-here
# or
export ANTHROPIC_API_KEY=your-key-here
```

## 🎯 Best Practices

1. **Organize documents** - Keep related documents in the same directory
2. **Use meaningful filenames** - They become document titles
3. **Regular indexing** - Re-add documents after updates
4. **Clear old index** - Use `docmind clear` to start fresh

## 🐛 Troubleshooting

### PDF parsing not working?
Install pdfplumber: `pip install pdfplumber`

### Search not finding relevant results?
- Check if documents are indexed: `docmind list`
- Try different query phrasing
- Increase max results: `docmind ask "query" -n 10`

### Index taking too much space?
Use `docmind clear` to remove the index and start fresh.
