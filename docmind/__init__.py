#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DocMind - Lightweight Local Document Intelligent Q&A Engine
轻量级本地文档智能问答引擎

A powerful CLI tool for intelligent document Q&A with local vector indexing.
Supports PDF, Markdown, TXT, JSON, and more formats.

Author: gitstq
License: MIT
Version: 1.0.0
"""

import argparse
import json
import os
import sys
import hashlib
import pickle
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
import textwrap

# Version info
__version__ = "1.0.0"
__author__ = "gitstq"

# ============================================================================
# Data Classes
# ============================================================================

@dataclass
class Document:
    """Represents a parsed document with metadata."""
    id: str
    title: str
    content: str
    source: str
    file_type: str
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    chunks: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SearchResult:
    """Represents a search result with relevance score."""
    document_id: str
    chunk: str
    score: float
    source: str
    title: str


@dataclass
class Config:
    """Configuration for DocMind."""
    index_dir: str = ".docmind_index"
    chunk_size: int = 500
    chunk_overlap: int = 50
    max_results: int = 5
    supported_formats: List[str] = field(default_factory=lambda: [
        ".txt", ".md", ".json", ".pdf", ".csv", ".html"
    ])


# ============================================================================
# Document Parsers
# ============================================================================

class DocumentParser:
    """Base document parser with common functionality."""
    
    @staticmethod
    def generate_id(content: str, source: str) -> str:
        """Generate unique document ID based on content hash."""
        hash_input = f"{source}:{content[:1000]}"
        return hashlib.md5(hash_input.encode()).hexdigest()[:12]
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks for better retrieval."""
        if len(text) <= chunk_size:
            return [text] if text.strip() else []
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence end within overlap region
                search_start = max(start + chunk_size - overlap, start)
                search_text = text[search_start:end + overlap]
                
                # Find last sentence boundary
                sentence_ends = [m.end() for m in re.finditer(r'[.!?。！？]\s*', search_text)]
                if sentence_ends:
                    end = search_start + sentence_ends[-1]
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap if end < len(text) else end
        
        return chunks


class TextParser(DocumentParser):
    """Parser for plain text files."""
    
    @classmethod
    def parse(cls, file_path: str, config: Config) -> Optional[Document]:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            title = Path(file_path).stem
            chunks = cls.chunk_text(content, config.chunk_size, config.chunk_overlap)
            
            return Document(
                id=cls.generate_id(content, file_path),
                title=title,
                content=content,
                source=file_path,
                file_type=".txt",
                chunks=chunks
            )
        except Exception as e:
            print(f"⚠️  Error parsing {file_path}: {e}")
            return None


class MarkdownParser(DocumentParser):
    """Parser for Markdown files with enhanced extraction."""
    
    @staticmethod
    def extract_title(content: str, file_path: str) -> str:
        """Extract title from first H1 heading or filename."""
        h1_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        if h1_match:
            return h1_match.group(1).strip()
        return Path(file_path).stem
    
    @staticmethod
    def extract_metadata(content: str) -> Dict[str, Any]:
        """Extract frontmatter metadata if present."""
        metadata = {}
        frontmatter_match = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
        if frontmatter_match:
            try:
                import yaml
                metadata = yaml.safe_load(frontmatter_match.group(1)) or {}
            except:
                pass
        return metadata
    
    @classmethod
    def parse(cls, file_path: str, config: Config) -> Optional[Document]:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Remove code blocks for cleaner chunking
            clean_content = re.sub(r'```[\s\S]*?```', '', content)
            clean_content = re.sub(r'`[^`]+`', '', clean_content)
            
            title = cls.extract_title(content, file_path)
            metadata = cls.extract_metadata(content)
            chunks = cls.chunk_text(clean_content, config.chunk_size, config.chunk_overlap)
            
            return Document(
                id=cls.generate_id(content, file_path),
                title=title,
                content=content,
                source=file_path,
                file_type=".md",
                chunks=chunks,
                metadata=metadata
            )
        except Exception as e:
            print(f"⚠️  Error parsing {file_path}: {e}")
            return None


class JSONParser(DocumentParser):
    """Parser for JSON files with smart extraction."""
    
    @classmethod
    def parse(cls, file_path: str, config: Config) -> Optional[Document]:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Convert JSON to readable text
            if isinstance(data, dict):
                content = cls._dict_to_text(data)
                title = data.get('title', data.get('name', Path(file_path).stem))
            elif isinstance(data, list):
                content = '\n'.join(
                    cls._dict_to_text(item) if isinstance(item, dict) else str(item)
                    for item in data
                )
                title = Path(file_path).stem
            else:
                content = str(data)
                title = Path(file_path).stem
            
            chunks = cls.chunk_text(content, config.chunk_size, config.chunk_overlap)
            
            return Document(
                id=cls.generate_id(content, file_path),
                title=title,
                content=content,
                source=file_path,
                file_type=".json",
                chunks=chunks
            )
        except Exception as e:
            print(f"⚠️  Error parsing {file_path}: {e}")
            return None
    
    @staticmethod
    def _dict_to_text(d: Dict, indent: int = 0) -> str:
        """Convert dictionary to human-readable text."""
        lines = []
        prefix = "  " * indent
        
        for key, value in d.items():
            if isinstance(value, dict):
                lines.append(f"{prefix}{key}:")
                lines.append(JSONParser._dict_to_text(value, indent + 1))
            elif isinstance(value, list):
                lines.append(f"{prefix}{key}: {', '.join(str(v) for v in value)}")
            else:
                lines.append(f"{prefix}{key}: {value}")
        
        return '\n'.join(lines)


class PDFParser(DocumentParser):
    """Parser for PDF files (requires PyPDF2 or pdfplumber)."""
    
    @classmethod
    def parse(cls, file_path: str, config: Config) -> Optional[Document]:
        try:
            # Try pdfplumber first (better text extraction)
            try:
                import pdfplumber
                text_parts = []
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text_parts.append(page_text)
                content = '\n\n'.join(text_parts)
            except ImportError:
                # Fallback to PyPDF2
                try:
                    from PyPDF2 import PdfReader
                    reader = PdfReader(file_path)
                    content = '\n\n'.join(
                        page.extract_text() or ''
                        for page in reader.pages
                    )
                except ImportError:
                    print("⚠️  PDF parsing requires 'pdfplumber' or 'PyPDF2'. Install with:")
                    print("    pip install pdfplumber")
                    return None
            
            title = Path(file_path).stem
            chunks = cls.chunk_text(content, config.chunk_size, config.chunk_overlap)
            
            return Document(
                id=cls.generate_id(content, file_path),
                title=title,
                content=content,
                source=file_path,
                file_type=".pdf",
                chunks=chunks
            )
        except Exception as e:
            print(f"⚠️  Error parsing {file_path}: {e}")
            return None


# ============================================================================
# Vector Index (Simple TF-IDF based)
# ============================================================================

class SimpleVectorIndex:
    """
    Lightweight vector index using TF-IDF for similarity search.
    No external ML dependencies required.
    """
    
    def __init__(self, index_dir: str):
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        
        self.documents: Dict[str, Document] = {}
        self.chunk_index: Dict[str, Tuple[str, str]] = {}  # chunk_id -> (doc_id, chunk)
        self.inverted_index: Dict[str, List[str]] = {}  # term -> [chunk_ids]
        self.idf_cache: Dict[str, float] = {}
        self.chunk_tfidf: Dict[str, Dict[str, float]] = {}
        
        self._load_index()
    
    def _load_index(self):
        """Load existing index from disk."""
        index_file = self.index_dir / "index.pkl"
        if index_file.exists():
            try:
                with open(index_file, 'rb') as f:
                    data = pickle.load(f)
                    self.documents = data.get('documents', {})
                    self.chunk_index = data.get('chunk_index', {})
                    self.inverted_index = data.get('inverted_index', {})
                    self.idf_cache = data.get('idf_cache', {})
                    self.chunk_tfidf = data.get('chunk_tfidf', {})
                print(f"📂 Loaded index with {len(self.documents)} documents")
            except Exception as e:
                print(f"⚠️  Could not load index: {e}")
    
    def _save_index(self):
        """Save index to disk."""
        index_file = self.index_dir / "index.pkl"
        try:
            with open(index_file, 'wb') as f:
                pickle.dump({
                    'documents': self.documents,
                    'chunk_index': self.chunk_index,
                    'inverted_index': self.inverted_index,
                    'idf_cache': self.idf_cache,
                    'chunk_tfidf': self.chunk_tfidf
                }, f)
        except Exception as e:
            print(f"⚠️  Could not save index: {e}")
    
    @staticmethod
    def tokenize(text: str) -> List[str]:
        """Simple tokenization with lowercasing and punctuation removal."""
        # Remove punctuation and split
        text = re.sub(r'[^\w\s\u4e00-\u9fff]', ' ', text.lower())
        # Split on whitespace
        tokens = text.split()
        # Filter short tokens
        return [t for t in tokens if len(t) > 1]
    
    def add_document(self, document: Document):
        """Add a document to the index."""
        self.documents[document.id] = document
        
        # Index each chunk
        for i, chunk in enumerate(document.chunks):
            chunk_id = f"{document.id}_{i}"
            self.chunk_index[chunk_id] = (document.id, chunk)
            
            # Tokenize and build inverted index
            tokens = self.tokenize(chunk)
            chunk_tf: Dict[str, float] = {}
            
            for token in tokens:
                # Term frequency
                chunk_tf[token] = chunk_tf.get(token, 0) + 1
                
                # Inverted index
                if token not in self.inverted_index:
                    self.inverted_index[token] = []
                if chunk_id not in self.inverted_index[token]:
                    self.inverted_index[token].append(chunk_id)
            
            # Normalize TF
            total_terms = len(tokens) if tokens else 1
            for token in chunk_tf:
                chunk_tf[token] /= total_terms
            
            self.chunk_tfidf[chunk_id] = chunk_tf
        
        # Update IDF cache
        total_chunks = len(self.chunk_index)
        for term in self.inverted_index:
            doc_freq = len(self.inverted_index[term])
            self.idf_cache[term] = (total_chunks / (doc_freq + 1)) ** 0.5
        
        self._save_index()
    
    def remove_document(self, doc_id: str):
        """Remove a document from the index."""
        if doc_id not in self.documents:
            return
        
        # Remove chunks
        chunks_to_remove = [
            cid for cid, (did, _) in self.chunk_index.items()
            if did == doc_id
        ]
        
        for chunk_id in chunks_to_remove:
            del self.chunk_index[chunk_id]
            if chunk_id in self.chunk_tfidf:
                del self.chunk_tfidf[chunk_id]
            
            # Update inverted index
            for term in list(self.inverted_index.keys()):
                if chunk_id in self.inverted_index[term]:
                    self.inverted_index[term].remove(chunk_id)
                if not self.inverted_index[term]:
                    del self.inverted_index[term]
        
        del self.documents[doc_id]
        self._save_index()
    
    def search(self, query: str, max_results: int = 5) -> List[SearchResult]:
        """Search for relevant chunks using TF-IDF similarity."""
        query_tokens = self.tokenize(query)
        
        if not query_tokens:
            return []
        
        # Calculate query TF-IDF
        query_tf: Dict[str, float] = {}
        for token in query_tokens:
            query_tf[token] = query_tf.get(token, 0) + 1
        
        total_terms = len(query_tokens)
        for token in query_tf:
            query_tf[token] /= total_terms
        
        # Score chunks
        scores: Dict[str, float] = {}
        
        for token in query_tokens:
            if token not in self.inverted_index:
                continue
            
            idf = self.idf_cache.get(token, 1.0)
            query_weight = query_tf[token] * idf
            
            for chunk_id in self.inverted_index[token]:
                chunk_weight = self.chunk_tfidf.get(chunk_id, {}).get(token, 0) * idf
                scores[chunk_id] = scores.get(chunk_id, 0) + query_weight * chunk_weight
        
        # Sort and return top results
        sorted_chunks = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:max_results]
        
        results = []
        for chunk_id, score in sorted_chunks:
            doc_id, chunk = self.chunk_index[chunk_id]
            doc = self.documents[doc_id]
            
            results.append(SearchResult(
                document_id=doc_id,
                chunk=chunk,
                score=score,
                source=doc.source,
                title=doc.title
            ))
        
        return results
    
    def get_stats(self) -> Dict[str, Any]:
        """Get index statistics."""
        return {
            "total_documents": len(self.documents),
            "total_chunks": len(self.chunk_index),
            "vocabulary_size": len(self.inverted_index),
            "index_size_mb": sum(
                len(pickle.dumps(obj))
                for obj in [self.documents, self.chunk_index, self.inverted_index]
            ) / (1024 * 1024)
        }


# ============================================================================
# Q&A Engine
# ============================================================================

class QAEngine:
    """
    Intelligent Q&A engine for document queries.
    Supports both local keyword matching and optional LLM integration.
    """
    
    def __init__(self, index: SimpleVectorIndex, config: Config):
        self.index = index
        self.config = config
    
    def ask(self, question: str, max_results: int = None) -> Dict[str, Any]:
        """
        Ask a question and get relevant document excerpts.
        
        Returns a dict with:
        - question: The original question
        - results: List of relevant chunks with scores
        - answer: Generated answer (if LLM available)
        - context: Combined context from top results
        """
        max_results = max_results or self.config.max_results
        
        # Search for relevant chunks
        results = self.index.search(question, max_results)
        
        if not results:
            return {
                "question": question,
                "results": [],
                "answer": None,
                "context": "No relevant documents found in the index.",
                "has_answer": False
            }
        
        # Build context
        context_parts = []
        for i, result in enumerate(results, 1):
            context_parts.append(
                f"[Source {i}: {result.title}]\n{result.chunk}"
            )
        
        context = '\n\n---\n\n'.join(context_parts)
        
        # Try to generate answer with LLM if available
        answer = self._generate_answer(question, context, results)
        
        return {
            "question": question,
            "results": [
                {
                    "source": r.source,
                    "title": r.title,
                    "relevance": round(r.score, 4),
                    "excerpt": r.chunk[:200] + "..." if len(r.chunk) > 200 else r.chunk
                }
                for r in results
            ],
            "answer": answer,
            "context": context,
            "has_answer": answer is not None
        }
    
    def _generate_answer(self, question: str, context: str, results: List[SearchResult]) -> Optional[str]:
        """Generate answer using available LLM or return None."""
        # Try OpenAI
        try:
            import openai
            client = openai.OpenAI()
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant. Answer the question based on the provided context. If the context doesn't contain enough information, say so."
                    },
                    {
                        "role": "user",
                        "content": f"Context:\n{context}\n\nQuestion: {question}"
                    }
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content
        except:
            pass
        
        # Try Anthropic
        try:
            import anthropic
            client = anthropic.Anthropic()
            
            message = client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=500,
                messages=[
                    {
                        "role": "user",
                        "content": f"Based on this context, answer the question. If the context doesn't contain enough information, say so.\n\nContext:\n{context}\n\nQuestion: {question}"
                    }
                ]
            )
            
            return message.content[0].text
        except:
            pass
        
        # Fallback: return best matching chunk
        if results:
            return f"Based on the documents, here's the most relevant information:\n\n{results[0].chunk}"
        
        return None


# ============================================================================
# Document Manager
# ============================================================================

class DocumentManager:
    """Manages document indexing and retrieval."""
    
    PARSERS = {
        '.txt': TextParser,
        '.md': MarkdownParser,
        '.markdown': MarkdownParser,
        '.json': JSONParser,
        '.pdf': PDFParser,
    }
    
    def __init__(self, config: Config):
        self.config = config
        self.index = SimpleVectorIndex(config.index_dir)
        self.qa_engine = QAEngine(self.index, config)
    
    def add_file(self, file_path: str) -> bool:
        """Add a single file to the index."""
        path = Path(file_path)
        
        if not path.exists():
            print(f"❌ File not found: {file_path}")
            return False
        
        ext = path.suffix.lower()
        
        if ext not in self.PARSERS:
            print(f"❌ Unsupported file type: {ext}")
            return False
        
        parser = self.PARSERS[ext]
        document = parser.parse(str(path), self.config)
        
        if document:
            self.index.add_document(document)
            print(f"✅ Indexed: {path.name} ({len(document.chunks)} chunks)")
            return True
        
        return False
    
    def add_directory(self, dir_path: str, recursive: bool = True) -> int:
        """Add all supported files from a directory."""
        dir_path = Path(dir_path)
        
        if not dir_path.is_dir():
            print(f"❌ Directory not found: {dir_path}")
            return 0
        
        pattern = '**/*' if recursive else '*'
        files = list(dir_path.glob(pattern))
        
        supported_files = [
            f for f in files
            if f.is_file() and f.suffix.lower() in self.PARSERS
        ]
        
        if not supported_files:
            print(f"⚠️  No supported files found in {dir_path}")
            return 0
        
        print(f"📚 Found {len(supported_files)} supported files")
        
        indexed = 0
        for file_path in supported_files:
            if self.add_file(str(file_path)):
                indexed += 1
        
        print(f"\n✅ Indexed {indexed}/{len(supported_files)} files")
        return indexed
    
    def remove_file(self, file_path: str) -> bool:
        """Remove a file from the index."""
        # Find document by source path
        for doc_id, doc in self.index.documents.items():
            if doc.source == file_path:
                self.index.remove_document(doc_id)
                print(f"🗑️  Removed: {file_path}")
                return True
        
        print(f"⚠️  Document not in index: {file_path}")
        return False
    
    def list_documents(self) -> List[Dict[str, Any]]:
        """List all indexed documents."""
        return [
            {
                "id": doc.id,
                "title": doc.title,
                "source": doc.source,
                "type": doc.file_type,
                "chunks": len(doc.chunks),
                "created": doc.created_at
            }
            for doc in self.index.documents.values()
        ]
    
    def ask(self, question: str, max_results: int = None) -> Dict[str, Any]:
        """Ask a question about indexed documents."""
        return self.qa_engine.ask(question, max_results)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get index statistics."""
        return self.index.get_stats()


# ============================================================================
# CLI Interface
# ============================================================================

class DocMindCLI:
    """Command-line interface for DocMind."""
    
    def __init__(self):
        self.config = Config()
        self.manager = DocumentManager(self.config)
    
    def run(self):
        """Main entry point."""
        parser = argparse.ArgumentParser(
            prog='docmind',
            description='🧠 DocMind - Lightweight Local Document Intelligent Q&A Engine',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog=textwrap.dedent('''
                Examples:
                  docmind add ./documents/report.pdf
                  docmind add ./docs --recursive
                  docmind ask "What is the main conclusion?"
                  docmind list
                  docmind stats
            ''')
        )
        
        parser.add_argument('-v', '--version', action='version', version=f'%(prog)s {__version__}')
        parser.add_argument('--index-dir', default='.docmind_index', help='Index storage directory')
        
        subparsers = parser.add_subparsers(dest='command', help='Available commands')
        
        # Add command
        add_parser = subparsers.add_parser('add', help='Add documents to the index')
        add_parser.add_argument('path', help='File or directory path')
        add_parser.add_argument('-r', '--recursive', action='store_true', help='Recursively scan directories')
        
        # Remove command
        remove_parser = subparsers.add_parser('remove', help='Remove a document from the index')
        remove_parser.add_argument('path', help='File path to remove')
        
        # Ask command
        ask_parser = subparsers.add_parser('ask', help='Ask a question about indexed documents')
        ask_parser.add_argument('question', help='Your question')
        ask_parser.add_argument('-n', '--max-results', type=int, default=5, help='Maximum results to return')
        
        # List command
        subparsers.add_parser('list', help='List all indexed documents')
        
        # Stats command
        subparsers.add_parser('stats', help='Show index statistics')
        
        # Interactive mode
        subparsers.add_parser('interactive', help='Start interactive Q&A session')
        
        # Clear command
        subparsers.add_parser('clear', help='Clear the entire index')
        
        args = parser.parse_args()
        
        # Update config
        self.config.index_dir = args.index_dir
        self.manager = DocumentManager(self.config)
        
        # Execute command
        if args.command == 'add':
            path = Path(args.path)
            if path.is_file():
                self.manager.add_file(str(path))
            elif path.is_dir():
                self.manager.add_directory(str(path), args.recursive)
            else:
                print(f"❌ Path not found: {args.path}")
                sys.exit(1)
        
        elif args.command == 'remove':
            self.manager.remove_file(args.path)
        
        elif args.command == 'ask':
            result = self.manager.ask(args.question, args.max_results)
            self._display_answer(result)
        
        elif args.command == 'list':
            docs = self.manager.list_documents()
            if not docs:
                print("📭 No documents indexed yet.")
                print("Use 'docmind add <path>' to add documents.")
            else:
                print(f"\n📚 Indexed Documents ({len(docs)}):\n")
                for doc in docs:
                    print(f"  📄 {doc['title']}")
                    print(f"     Source: {doc['source']}")
                    print(f"     Chunks: {doc['chunks']}")
                    print()
        
        elif args.command == 'stats':
            stats = self.manager.get_stats()
            print("\n📊 Index Statistics:\n")
            print(f"  📄 Documents: {stats['total_documents']}")
            print(f"  📝 Chunks: {stats['total_chunks']}")
            print(f"  📖 Vocabulary: {stats['vocabulary_size']} terms")
            print(f"  💾 Index Size: {stats['index_size_mb']:.2f} MB")
            print()
        
        elif args.command == 'interactive':
            self._interactive_mode()
        
        elif args.command == 'clear':
            self._clear_index()
        
        else:
            parser.print_help()
    
    def _display_answer(self, result: Dict[str, Any]):
        """Display the answer in a formatted way."""
        print(f"\n{'='*60}")
        print(f"❓ Question: {result['question']}")
        print('='*60)
        
        if result['has_answer']:
            print(f"\n💡 Answer:\n")
            print(textwrap.fill(result['answer'], width=70))
        
        print(f"\n📖 Sources ({len(result['results'])}):\n")
        for i, r in enumerate(result['results'], 1):
            print(f"  [{i}] {r['title']} (relevance: {r['relevance']:.3f})")
            print(f"      {r['excerpt'][:100]}...")
            print()
    
    def _interactive_mode(self):
        """Start an interactive Q&A session."""
        print("\n🧠 DocMind Interactive Mode")
        print("Type your questions (or 'quit' to exit)\n")
        
        while True:
            try:
                question = input("❓ > ").strip()
                
                if question.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Goodbye!")
                    break
                
                if not question:
                    continue
                
                result = self.manager.ask(question)
                self._display_answer(result)
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except EOFError:
                break
    
    def _clear_index(self):
        """Clear the entire index."""
        import shutil
        index_path = Path(self.config.index_dir)
        
        if index_path.exists():
            shutil.rmtree(index_path)
            print("🗑️  Index cleared successfully.")
        else:
            print("📭 Index is already empty.")


# ============================================================================
# Main Entry Point
# ============================================================================

def main():
    """Main entry point for the CLI."""
    cli = DocMindCLI()
    cli.run()


if __name__ == '__main__':
    main()
