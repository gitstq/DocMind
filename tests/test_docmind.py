#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for DocMind
"""

import os
import sys
import tempfile
import shutil
import unittest
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from docmind import (
    Config, Document, DocumentParser, TextParser, 
    MarkdownParser, JSONParser, SimpleVectorIndex, QAEngine, DocumentManager
)


class TestDocumentParser(unittest.TestCase):
    """Test document parsing functionality."""
    
    def test_generate_id(self):
        """Test ID generation is consistent."""
        id1 = DocumentParser.generate_id("test content", "test.txt")
        id2 = DocumentParser.generate_id("test content", "test.txt")
        self.assertEqual(id1, id2)
        
        id3 = DocumentParser.generate_id("different content", "test.txt")
        self.assertNotEqual(id1, id3)
    
    def test_chunk_text(self):
        """Test text chunking."""
        text = "This is a test sentence. " * 100
        chunks = DocumentParser.chunk_text(text, chunk_size=100, overlap=20)
        
        self.assertTrue(len(chunks) > 1)
        for chunk in chunks:
            self.assertTrue(len(chunk) <= 120)  # Allow some overflow for sentence boundaries
    
    def test_chunk_empty_text(self):
        """Test chunking empty text."""
        chunks = DocumentParser.chunk_text("")
        self.assertEqual(chunks, [])
        
        chunks = DocumentParser.chunk_text("   ")
        self.assertEqual(chunks, [])


class TestTextParser(unittest.TestCase):
    """Test text file parsing."""
    
    def setUp(self):
        self.config = Config()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_parse_txt_file(self):
        """Test parsing a text file."""
        file_path = os.path.join(self.temp_dir, "test.txt")
        with open(file_path, 'w') as f:
            f.write("This is a test document.\nIt has multiple lines.\nFor testing purposes.")
        
        doc = TextParser.parse(file_path, self.config)
        
        self.assertIsNotNone(doc)
        self.assertEqual(doc.title, "test")
        self.assertEqual(doc.file_type, ".txt")
        self.assertTrue(len(doc.content) > 0)
        self.assertTrue(len(doc.chunks) > 0)


class TestMarkdownParser(unittest.TestCase):
    """Test Markdown file parsing."""
    
    def setUp(self):
        self.config = Config()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_extract_title(self):
        """Test title extraction from Markdown."""
        content = "# My Document Title\n\nSome content here."
        title = MarkdownParser.extract_title(content, "test.md")
        self.assertEqual(title, "My Document Title")
        
        content = "No heading here"
        title = MarkdownParser.extract_title(content, "test.md")
        self.assertEqual(title, "test")
    
    def test_parse_markdown_file(self):
        """Test parsing a Markdown file."""
        file_path = os.path.join(self.temp_dir, "test.md")
        with open(file_path, 'w') as f:
            f.write("# Test Document\n\n```python\nprint('hello')\n```\n\nSome **bold** text.")
        
        doc = MarkdownParser.parse(file_path, self.config)
        
        self.assertIsNotNone(doc)
        self.assertEqual(doc.title, "Test Document")
        self.assertEqual(doc.file_type, ".md")


class TestJSONParser(unittest.TestCase):
    """Test JSON file parsing."""
    
    def setUp(self):
        self.config = Config()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_parse_json_dict(self):
        """Test parsing a JSON dictionary."""
        file_path = os.path.join(self.temp_dir, "test.json")
        with open(file_path, 'w') as f:
            f.write('{"title": "Test", "content": "Hello world", "tags": ["a", "b"]}')
        
        doc = JSONParser.parse(file_path, self.config)
        
        self.assertIsNotNone(doc)
        self.assertEqual(doc.title, "Test")
        self.assertEqual(doc.file_type, ".json")
    
    def test_parse_json_list(self):
        """Test parsing a JSON list."""
        file_path = os.path.join(self.temp_dir, "list.json")
        with open(file_path, 'w') as f:
            f.write('[{"name": "Item 1"}, {"name": "Item 2"}]')
        
        doc = JSONParser.parse(file_path, self.config)
        
        self.assertIsNotNone(doc)
        self.assertEqual(doc.title, "list")


class TestSimpleVectorIndex(unittest.TestCase):
    """Test vector index functionality."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.config = Config(index_dir=self.temp_dir)
        self.index = SimpleVectorIndex(self.temp_dir)
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_add_and_search(self):
        """Test adding documents and searching."""
        doc = Document(
            id="test1",
            title="Test Document",
            content="Python is a programming language. Python is popular for data science.",
            source="test.txt",
            file_type=".txt",
            chunks=["Python is a programming language.", "Python is popular for data science."]
        )
        
        self.index.add_document(doc)
        
        results = self.index.search("Python programming", max_results=2)
        
        self.assertTrue(len(results) > 0)
        self.assertEqual(results[0].document_id, "test1")
    
    def test_remove_document(self):
        """Test removing a document."""
        doc = Document(
            id="test2",
            title="Another Document",
            content="JavaScript is another language.",
            source="test2.txt",
            file_type=".txt",
            chunks=["JavaScript is another language."]
        )
        
        self.index.add_document(doc)
        self.assertIn("test2", self.index.documents)
        
        self.index.remove_document("test2")
        self.assertNotIn("test2", self.index.documents)
    
    def test_get_stats(self):
        """Test getting index statistics."""
        doc = Document(
            id="test3",
            title="Stats Test",
            content="Content for stats testing.",
            source="test3.txt",
            file_type=".txt",
            chunks=["Content for stats testing."]
        )
        
        self.index.add_document(doc)
        stats = self.index.get_stats()
        
        self.assertEqual(stats["total_documents"], 1)
        self.assertEqual(stats["total_chunks"], 1)


class TestDocumentManager(unittest.TestCase):
    """Test document manager functionality."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.config = Config(index_dir=os.path.join(self.temp_dir, ".index"))
        self.manager = DocumentManager(self.config)
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_add_file(self):
        """Test adding a file."""
        file_path = os.path.join(self.temp_dir, "test.txt")
        with open(file_path, 'w') as f:
            f.write("Test content for document manager.")
        
        result = self.manager.add_file(file_path)
        self.assertTrue(result)
        
        docs = self.manager.list_documents()
        self.assertEqual(len(docs), 1)
    
    def test_add_directory(self):
        """Test adding a directory."""
        # Create test files
        os.makedirs(os.path.join(self.temp_dir, "docs"))
        
        with open(os.path.join(self.temp_dir, "docs", "file1.txt"), 'w') as f:
            f.write("File 1 content")
        
        with open(os.path.join(self.temp_dir, "docs", "file2.md"), 'w') as f:
            f.write("# File 2\n\nContent here.")
        
        count = self.manager.add_directory(os.path.join(self.temp_dir, "docs"))
        self.assertEqual(count, 2)
    
    def test_ask_question(self):
        """Test asking questions."""
        file_path = os.path.join(self.temp_dir, "qa_test.txt")
        with open(file_path, 'w') as f:
            f.write("The capital of France is Paris. Paris is known for the Eiffel Tower.")
        
        self.manager.add_file(file_path)
        
        result = self.manager.ask("What is the capital of France?")
        
        self.assertEqual(result["question"], "What is the capital of France?")
        self.assertTrue(len(result["results"]) > 0)


if __name__ == '__main__':
    unittest.main()
