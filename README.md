# 🛡️ CodeSentinel — AI-Powered Code Reviewer

<div align="center">



**An AI-powered CLI tool that automatically reviews your code, detects bugs, memory leaks, and security vulnerabilities — and posts results directly to GitHub Pull Requests.**

*Inspired by Google's internal Critique tool and Gemini Code Assist*

</div>

---

## 📸 Demo

```
$ codesentinel review main.cpp

CodeSentinel reviewing main.cpp (C++)

┌──────────────────────── CodeSentinel Report ────────────────────────┐
│  main.cpp                                                           │
│  6 issue(s) found:  ● 5 critical  ● 1 warning  ● 0 info            │
└─────────────────────────────────────────────────────────────────────┘

● [CRITICAL]  Line 7   Division By Zero
  Problem: No check for b == 0 before dividing
  Fix:     Add: if (b == 0) return -1;

● [CRITICAL]  Line 14  Memory Leak
  Problem: Allocated with new[] but never freed
  Fix:     Add delete[] arr before function ends

● [CRITICAL]  Line 20  Uninitialized Variable
  Problem: Variable x used before initialization
  Fix:     Initialize: int x = 0;

● [CRITICAL]  Line 27  Out Of Bounds Access
  Problem: Array accessed beyond its size
  Fix:     Ensure index stays within bounds (0-4)

┌──────────────────────────── Summary ────────────────────────────────┐
│ Code Health Score: 20/100                                           │
│   Fix 5 critical issue(s) to improve your score.                   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔍 **AI Code Review** | Detects bugs, memory leaks, security issues with line numbers |
| 📁 **Folder Scanner** | Scan entire projects at once |
| 🔧 **Auto Fix Mode** | AI generates fixed version of your code |
| 📊 **Health Score** | 0-100 score based on issue severity |
| 📝 **History Tracking** | Save and view past reviews over time |
| 🐙 **GitHub PR Integration** | Auto-posts review comments on Pull Requests |
| 🎨 **Color-coded Output** | Critical/Warning/Info with rich terminal UI |

---

## 🏗️ Project Structure

```
CodeSentinel/
├── main.py              # CLI entry point (review, scan, fix, history, pr)
├── reviewer.py          # AI review engine (Groq + LLaMA 3.3)
├── report.py            # Color-coded terminal output (Rich)
├── fixer.py             # AI code fix generator
├── github_reviewer.py   # GitHub PR integration
├── requirements.txt     # Dependencies
└── test_sample.cpp      # Sample buggy C++ file for testing
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- [Groq API Key](https://console.groq.com) (free)
- [GitHub Personal Access Token](https://github.com/settings/tokens) (for PR feature)

### Installation

```bash
# Clone the repo
git clone https://github.com/yashaachar/CodeSentinel---AI.git
cd CodeSentinel---AI

# Install dependencies
pip install -r requirements.txt

# Set API keys
export GROQ_API_KEY="your_groq_key"        # Mac/Linux
export GITHUB_TOKEN="your_github_token"    # Mac/Linux

# Windows PowerShell
$env:GROQ_API_KEY="your_groq_key"
$env:GITHUB_TOKEN="your_github_token"
```

---

## 💻 Usage

### Review a single file
```bash
python main.py review main.cpp
python main.py review script.py
python main.py review app.js
```

### Scan entire folder
```bash
python main.py scan ./src
python main.py scan D:\MyProject
```

### Auto-fix a file
```bash
python main.py fix main.cpp
# Saves fixed version as main_fixed.cpp
```

### Save review to history
```bash
python main.py review main.cpp --save
python main.py history
```

### Review a GitHub Pull Request
```bash
python main.py pr owner/repo 1
# Posts AI review comments directly on the PR
```

---

## 🔍 What It Detects

### Critical Issues 🔴
- Memory leaks (`new` without `delete`)
- Division by zero
- Uninitialized variables
- Out-of-bounds array access
- Security vulnerabilities
- Undefined behavior

### Warnings 🟡
- Bad practices
- Performance issues
- Logic errors
- Missing error handling

### Info 🔵
- Naming improvements
- Code organization
- Refactoring suggestions
- Documentation hints

---

## 🐙 GitHub PR Integration

CodeSentinel automatically reviews code and posts structured comments on Pull Requests:

```
🔍 CodeSentinel Review — main.cpp

7 issue(s) found: 🔴 6 critical · 🟡 1 warning · 🔵 0 info

🔴 [CRITICAL] Line 14 — Memory Leak
- Problem: Allocated with new[] but never freed
- Fix: Add delete[] arr before function ends

Code Health Score: 20/100

> Reviewed by CodeSentinel — AI-powered code reviewer
```

---

## 🧠 DSA Concepts Used

| Concept | Where Used |
|---|---|
| **HashMap** | Caching repeated review patterns |
| **Graph** | Function call dependency analysis |
| **Queue** | Processing multiple files in scan mode |
| **Stack** | Tracking nested code structure |

---

## 🔗 Connection to Google

This project is inspired by real tools used at Google:

| Google Tool | What It Does | CodeSentinel Equivalent |
|---|---|---|
| **Critique** | Internal code review tool | CLI review + PR integration |
| **Gemini Code Assist** | AI-powered code suggestions | AI review engine |
| **ErrorProne** | Static analysis for Java | Multi-language bug detection |

---

## 🛠️ Tech Stack

- **Python** — Core language
- **Groq API + LLaMA 3.3 70B** — AI review engine
- **Rich** — Beautiful terminal UI
- **Click** — CLI framework
- **GitHub REST API** — PR integration
- **tree-sitter** — Code structure parsing

---

## 📈 Roadmap

- [x] Phase 1 — CLI + AI review
- [x] Phase 2 — Folder scanner + Fix mode + History
- [x] Phase 3 — GitHub PR integration
- [ ] Phase 4 — VS Code extension (inline warnings)
- [ ] Phase 5 — Web dashboard

---

## 👨‍💻 Author

**Yasha V Achar**
- GitHub: [@yashaachar](https://github.com/yashaachar)
- Project: [CodeSentinel](https://github.com/yashaachar/CodeSentinel---AI)

---

<div align="center">

⭐ Star this repo if you find it useful!

*Built as a portfolio project targeting Google SWE roles*

</div>
