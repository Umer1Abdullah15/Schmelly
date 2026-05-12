# 🐍 Schmelly — Python Code Smell Detector

> A static analysis tool that automatically detects common code smells in Python source files using AST parsing, with configurable thresholds and JSON report output.

---

## 📌 What is Schmelly?

**Schmelly** is a Python-based static code analysis tool built for **Software Re-engineering**. It scans `.py` files and identifies six classic code smells that indicate poor design, maintainability issues, or technical debt — all without executing the code.

---

## 🔍 Detected Code Smells

| Smell | What It Finds |
|---|---|
| **Long Method** | Functions exceeding a configurable line count or branch complexity threshold |
| **God Class** | Classes with too many methods, fields, or lines — violating Single Responsibility |
| **Duplicated Code** | Structurally identical code blocks (even if variable names differ) using AST normalization |
| **Large Parameter List** | Functions with more parameters than the configured maximum |
| **Magic Numbers** | Hardcoded numeric literals used directly in logic (with a customizable ignore list) |
| **Feature Envy** | Methods that access another object's data far more than their own class's data |

---

## 📁 Project Structure

```
Schmelly/
├── detect_smells.py          # Main CLI tool — the core smell detector
├── bank_portal_smelly.py     # Sample Python file with intentional code smells
├── test_bank_portal_smelly.py# Unit tests for the smelly bank portal
├── config.yaml               # Configurable detection thresholds
├── Testing Sample/           # Additional smelly Python files for testing
│   ├── course_portal_smelly.py
│   ├── student_portal_smelly.py
│   └── university_portal_smelly.py
└── docs/
    ├── smells.md             # Documentation of intentional smells in bank_portal_smelly.py
    └── smell_report.json     # Sample generated report output
```

---

## 🚀 Usage

### Analyze a single file
```bash
python detect_smells.py --files bank_portal_smelly.py
```

### Analyze a directory recursively
```bash
python detect_smells.py --dir ./Testing\ Sample --config config.yaml
```

### Run only specific smells
```bash
python detect_smells.py --files bank_portal_smelly.py --only LongMethod,DuplicatedCode
```

### Exclude specific smells
```bash
python detect_smells.py --files bank_portal_smelly.py --exclude MagicNumbers
```

### Save output to a custom path
```bash
python detect_smells.py --files bank_portal_smelly.py --save my_report.json
```

### Print a short summary instead of full details
```bash
python detect_smells.py --files bank_portal_smelly.py --short
```

---

## ⚙️ Configuration (`config.yaml`)

All thresholds are configurable via `config.yaml`. You can also enable or disable individual detectors:

```yaml
LongMethod:
  enabled: true
  max_lines: 30         # Flag functions longer than this many lines
  max_branches: 6       # Flag functions with more branches than this

GodClass:
  enabled: true
  max_methods: 10
  max_fields: 12
  max_lines: 300

DuplicatedCode:
  enabled: true
  min_sequence: 3       # Minimum number of consecutive matching statements

LargeParameterList:
  enabled: true
  max_params: 5

MagicNumbers:
  enabled: true
  ignore: [0, 1, -1]   # Numbers to whitelist (won't be flagged)

FeatureEnvy:
  enabled: true
  min_external_accesses: 4
```

> **CLI flags take precedence over `config.yaml`.**

---

## 📊 Output

Schmelly prints findings to the terminal and saves a structured **JSON report**:

```json
{
  "files": ["bank_portal_smelly.py"],
  "active_smells": ["LongMethod", "GodClass", ...],
  "thresholds_used": { ... },
  "findings": [
    {
      "smell": "LongMethod",
      "file": "bank_portal_smelly.py",
      "start": 95,
      "end": 140,
      "message": "Function 'request_loan' is long (45 lines) or complex (8 branches)."
    }
  ],
  "summary": {
    "GodClass": 1,
    "LongMethod": 2,
    ...
  }
}
```

---

## 🧪 Running Tests

Unit tests are provided for the sample `bank_portal_smelly.py` module:

```bash
python -m unittest test_bank_portal_smelly.py -v
```

---

## 🛠️ Requirements

- **Python 3.8+** (uses `ast.parse`, `ast.end_lineno`, and f-strings)
- No external dependencies — uses only the Python standard library

---

## 📝 Sample Files

The `bank_portal_smelly.py` and `Testing Sample/` directory contain Python files with **deliberately introduced code smells** for testing and demonstration. Each smell is documented in [`docs/smells.md`](docs/smells.md).

### Smells in `bank_portal_smelly.py`

| Smell | Location | Severity |
|---|---|---|
| Long Method | `monthly_process`, `request_loan` | 🔴 High |
| God Class | `BankManager` class | 🔴 High |
| Duplicated Code | `deposit`, `withdraw`, `transfer` | 🟠 Medium |
| Large Parameter List | `create_account()` | 🟠 Medium |
| Magic Numbers | Throughout the file | 🟡 Medium |
| Feature Envy | `Analytics.summary`, `Analytics.dangerous_fix` | 🔴 High |

---

## 🔬 How It Works

Schmelly parses Python files into an **Abstract Syntax Tree (AST)** and walks the tree to:

1. Count lines and branches per function (Long Method)
2. Count methods, fields, and lines per class (God Class)
3. Normalize statements (replacing variable names and literals with placeholders) and find repeated sequences (Duplicated Code)
4. Count function arguments (Large Parameter List)
5. Flag raw numeric literals not in the ignore list (Magic Numbers)
6. Compare `self.*` vs external object accesses per method (Feature Envy)

---

*Built for SRe Assignment 02 — Software Re-engineering course.*
