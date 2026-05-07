<div align="center">

# 🧠 DocMind

### Lightweight Local Document Intelligent Q&A Engine
### 轻量级本地文档智能问答引擎

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![GitHub stars](https://img.shields.io/github/stars/gitstq/DocMind.svg)](https://github.com/gitstq/DocMind/stargazers)

**[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)**

</div>

---

<a name="english"></a>
## 📚 English

### 🎉 Project Introduction

**DocMind** is a powerful command-line tool for intelligent document Q&A with local vector indexing. It allows you to index and search through your local documents intelligently, all without requiring external ML dependencies or internet connection.

**Core Value:**
- 🔒 **Privacy First** - All processing happens locally on your machine
- ⚡ **Lightning Fast** - TF-IDF based vector index for quick retrieval
- 🎯 **Zero Dependencies** - Core functionality works without external packages
- 🌐 **Offline Ready** - Works completely offline, no API calls required

**Inspiration:** This project was inspired by the need for a lightweight, privacy-focused alternative to cloud-based document Q&A tools like kotaemon. While kotaemon is excellent for web-based RAG applications, DocMind focuses on CLI-first, offline-capable document intelligence.

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 📄 **Multi-Format Support** | TXT, Markdown, JSON, PDF (optional) |
| 🔍 **Intelligent Search** | TF-IDF vector similarity search |
| 💬 **Interactive Q&A** | Interactive mode for multiple queries |
| 🧩 **Smart Chunking** | Sentence-aware text chunking |
| 📊 **Index Statistics** | Track documents, chunks, vocabulary |
| 🤖 **LLM Integration** | Optional OpenAI/Anthropic support |

### 🚀 Quick Start

#### Requirements
- Python 3.8 or higher
- No external dependencies required for core functionality

#### Installation

```bash
# Install from PyPI (coming soon)
pip install docmind

# Or install from source
git clone https://github.com/gitstq/DocMind.git
cd DocMind
pip install -e .
```

#### Basic Usage

```bash
# Add documents to index
docmind add ./your-documents --recursive

# Ask a question
docmind ask "What is the main conclusion?"

# Start interactive mode
docmind interactive

# List indexed documents
docmind list

# Show statistics
docmind stats
```

### 📖 Detailed Usage Guide

#### Adding Documents

```bash
# Add a single file
docmind add report.pdf

# Add a directory recursively
docmind add ./documents -r

# Add with custom index location
docmind add ./docs --index-dir /path/to/index
```

#### Asking Questions

```bash
# Basic question
docmind ask "What are the key findings?"

# Specify max results
docmind ask "Summary of the document" -n 10
```

#### Interactive Mode

```bash
$ docmind interactive

🧠 DocMind Interactive Mode
Type your questions (or 'quit' to exit)

❓ > What is DocMind?
============================================================
❓ Question: What is DocMind?
============================================================

💡 Answer:
DocMind is a powerful command-line tool for intelligent document Q&A...

📖 Sources (2):
  [1] sample.txt (relevance: 0.852)
      DocMind is a powerful command-line tool...
```

### 💡 Design Philosophy

**Why TF-IDF instead of embeddings?**
- Zero external dependencies
- Works completely offline
- Fast indexing and search
- No GPU required
- Predictable behavior

**Architecture:**
```
Documents → Parser → Chunks → TF-IDF Index → Search → Results
                                    ↓
                              Optional LLM
```

### 📦 Installation Options

```bash
# Core installation (no PDF support)
pip install docmind

# With PDF support
pip install docmind[pdf]

# With LLM integration
pip install docmind[llm]

# Everything
pip install docmind[all]
```

### 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'feat: add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="简体中文"></a>
## 📚 简体中文

### 🎉 项目介绍

**DocMind** 是一款强大的命令行工具，用于本地文档智能问答。它使用轻量级 TF-IDF 向量索引，让您能够智能地搜索本地文档，无需外部 ML 依赖或网络连接。

**核心价值：**
- 🔒 **隐私优先** - 所有处理都在本地完成
- ⚡ **极速响应** - 基于 TF-IDF 的向量索引快速检索
- 🎯 **零依赖** - 核心功能无需外部包
- 🌐 **离线可用** - 完全离线工作，无需 API 调用

**灵感来源：** 本项目受 kotaemon 等 RAG 工具启发，但专注于 CLI 优先、离线优先的文档智能场景。与 kotaemon 的 Web 应用定位不同，DocMind 专为命令行用户设计。

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📄 **多格式支持** | TXT、Markdown、JSON、PDF（可选） |
| 🔍 **智能搜索** | TF-IDF 向量相似度搜索 |
| 💬 **交互问答** | 支持多轮交互查询 |
| 🧩 **智能分块** | 句子感知的文本分块 |
| 📊 **索引统计** | 追踪文档、分块、词汇量 |
| 🤖 **LLM 集成** | 可选 OpenAI/Anthropic 支持 |

### 🚀 快速开始

#### 环境要求
- Python 3.8 或更高版本
- 核心功能无需外部依赖

#### 安装

```bash
# 从 PyPI 安装（即将推出）
pip install docmind

# 或从源码安装
git clone https://github.com/gitstq/DocMind.git
cd DocMind
pip install -e .
```

#### 基本用法

```bash
# 添加文档到索引
docmind add ./your-documents --recursive

# 提问
docmind ask "主要结论是什么？"

# 启动交互模式
docmind interactive

# 列出已索引文档
docmind list

# 显示统计信息
docmind stats
```

### 📖 详细使用指南

#### 添加文档

```bash
# 添加单个文件
docmind add report.pdf

# 递归添加目录
docmind add ./documents -r

# 指定索引位置
docmind add ./docs --index-dir /path/to/index
```

#### 提问

```bash
# 基本提问
docmind ask "关键发现是什么？"

# 指定最大结果数
docmind ask "文档摘要" -n 10
```

#### 交互模式

```bash
$ docmind interactive

🧠 DocMind 交互模式
输入您的问题（输入 'quit' 退出）

❓ > DocMind 是什么？
============================================================
❓ 问题: DocMind 是什么？
============================================================

💡 回答:
DocMind 是一款强大的命令行工具，用于智能文档问答...

📖 来源 (2):
  [1] sample.txt (相关度: 0.852)
      DocMind 是一款强大的命令行工具...
```

### 💡 设计思路

**为什么选择 TF-IDF 而不是向量嵌入？**
- 零外部依赖
- 完全离线工作
- 快速索引和搜索
- 无需 GPU
- 行为可预测

**架构设计：**
```
文档 → 解析器 → 分块 → TF-IDF 索引 → 搜索 → 结果
                              ↓
                         可选 LLM
```

### 📦 安装选项

```bash
# 核心安装（无 PDF 支持）
pip install docmind

# 带 PDF 支持
pip install docmind[pdf]

# 带 LLM 集成
pip install docmind[llm]

# 完整安装
pip install docmind[all]
```

### 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

### 📄 开源协议

本项目采用 MIT 协议开源 - 详见 [LICENSE](LICENSE) 文件。

---

<a name="繁體中文"></a>
## 📚 繁體中文

### 🎉 專案介紹

**DocMind** 是一款強大的命令列工具，用於本地文件智慧問答。它使用輕量級 TF-IDF 向量索引，讓您能夠智慧地搜尋本地文件，無需外部 ML 依賴或網路連線。

**核心價值：**
- 🔒 **隱私優先** - 所有處理都在本地完成
- ⚡ **極速回應** - 基於 TF-IDF 的向量索引快速檢索
- 🎯 **零依賴** - 核心功能無需外部套件
- 🌐 **離線可用** - 完全離線工作，無需 API 呼叫

**靈感來源：** 本專案受 kotaemon 等 RAG 工具啟發，但專注於 CLI 優先、離線優先的文件智慧場景。與 kotaemon 的 Web 應用定位不同，DocMind 專為命令列使用者設計。

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📄 **多格式支援** | TXT、Markdown、JSON、PDF（可選） |
| 🔍 **智慧搜尋** | TF-IDF 向量相似度搜尋 |
| 💬 **互動問答** | 支援多輪互動查詢 |
| 🧩 **智慧分塊** | 句子感知的文字分塊 |
| 📊 **索引統計** | 追蹤文件、分塊、詞彙量 |
| 🤖 **LLM 整合** | 可選 OpenAI/Anthropic 支援 |

### 🚀 快速開始

#### 環境要求
- Python 3.8 或更高版本
- 核心功能無需外部依賴

#### 安裝

```bash
# 從 PyPI 安裝（即將推出）
pip install docmind

# 或從原始碼安裝
git clone https://github.com/gitstq/DocMind.git
cd DocMind
pip install -e .
```

#### 基本用法

```bash
# 新增文件到索引
docmind add ./your-documents --recursive

# 提問
docmind ask "主要結論是什麼？"

# 啟動互動模式
docmind interactive

# 列出已索引文件
docmind list

# 顯示統計資訊
docmind stats
```

### 📖 詳細使用指南

#### 新增文件

```bash
# 新增單一檔案
docmind add report.pdf

# 遞迴新增目錄
docmind add ./documents -r

# 指定索引位置
docmind add ./docs --index-dir /path/to/index
```

#### 提問

```bash
# 基本提問
docmind ask "關鍵發現是什麼？"

# 指定最大結果數
docmind ask "文件摘要" -n 10
```

#### 互動模式

```bash
$ docmind interactive

🧠 DocMind 互動模式
輸入您的問題（輸入 'quit' 退出）

❓ > DocMind 是什麼？
============================================================
❓ 問題: DocMind 是什麼？
============================================================

💡 回答:
DocMind 是一款強大的命令列工具，用於智慧文件問答...

📖 來源 (2):
  [1] sample.txt (相關度: 0.852)
      DocMind 是一款強大的命令列工具...
```

### 💡 設計思路

**為什麼選擇 TF-IDF 而不是向量嵌入？**
- 零外部依賴
- 完全離線工作
- 快速索引和搜尋
- 無需 GPU
- 行為可預測

### 📦 安裝選項

```bash
# 核心安裝（無 PDF 支援）
pip install docmind

# 带 PDF 支援
pip install docmind[pdf]

# 带 LLM 整合
pip install docmind[llm]

# 完整安裝
pip install docmind[all]
```

### 🤝 貢獻指南

歡迎貢獻！請遵循以下步驟：

1. Fork 本倉庫
2. 建立特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 建立 Pull Request

### 📄 開源協議

本專案採用 MIT 協議開源 - 詳見 [LICENSE](LICENSE) 檔案。

---

<div align="center">

**Made with ❤️ by [gitstq](https://github.com/gitstq)**

**⭐ If you find this project useful, please consider giving it a star! ⭐**

</div>
