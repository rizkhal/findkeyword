# Multi-Platform Scraper CLI

## Installation

### 1. Make Sure Python Is Installed

Minimum **Python 3.9+**

```bash
python --version
```

### 2. (Optional) Create a Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

If a `requirements.txt` file is available:

```bash
pip install -r requirements.txt
```

---

## Usage

### General Format

```bash
python main.py --platform <platform> [additional-arguments]
```

### Supported Platforms

- **x** — Twitter / X
- **youtube** — YouTube

---

### Examples

#### Twitter / X

```bash
python main.py --platform x --keyword "ai tools" --limit 50
```

#### YouTube

```bash
python main.py --platform youtube --query "react tutorial" --max-results 20
```

---

## Notes

- The `--platform` argument is **required**
- All arguments except `--platform` are forwarded directly to the selected platform module
- Each platform is responsible for parsing its own arguments
