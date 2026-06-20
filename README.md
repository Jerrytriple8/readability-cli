# readability-cli

A command-line tool that analyzes text readability using multiple well-known formulas.

## Features

- **Flesch Reading Ease** — score 0–100 (higher = easier)
- **Flesch-Kincaid Grade** — US school grade level
- **Gunning Fog Index** — years of education needed
- **Coleman-Liau Index** — grade level based on characters
- **SMOG Index** — years of education needed (best for health materials)
- **Automated Readability Index (ARI)** — grade level based on characters per word
- **Dale-Chall Score** — uses a 3000-word familiar word list

## Install

```bash
pip install readability-cli
```

Or run directly:

```bash
python readability/main.py <file.txt>
cat file.txt | python readability/main.py -
```

## Usage

```bash
# Analyze a file
readability essay.txt

# Analyze from stdin
echo "The quick brown fox jumps over the lazy dog." | readability -

# Show only the Flesch-Kincaid grade
readability --metric flesch-kincaid article.md

# Output as JSON
readability --json report.txt

# Analyze all .md files in a directory
find docs/ -name '*.md' -exec readability {} +
```

## Example Output

```
┌─────────────────────────────────────────────┐
│  readability-cli — Text Analysis Report     │
├─────────────────────────────────────────────┤
│  File:            essay.txt                 │
│  Words:           1,247                     │
│  Sentences:       68                        │
│  Syllables:       1,891                     │
│  Characters:      6,102                     │
│  Avg Words/Sent:  18.3                      │
│  Avg Syllables/W: 1.52                      │
├─────────────────────────────────────────────┤
│  Flesch Reading Ease:     62.4  (Standard)  │
│  Flesch-Kincaid Grade:    8.2              │
│  Gunning Fog Index:       10.7             │
│  Coleman-Liau Index:      9.1              │
│  SMOG Index:              8.9              │
│  ARI:                     7.8              │
│  Dale-Chall Score:        7.1  (Fairly Difficult) │
└─────────────────────────────────────────────┘
```

## Reading Level Guide

| Score (Flesch) | Level              |
|---------------|---------------------|
| 90–100        | Very Easy           |
| 80–89         | Easy                |
| 70–79         | Fairly Easy         |
| 60–69         | Standard            |
| 50–59         | Fairly Difficult    |
| 30–49         | Difficult           |
| 0–29          | Very Confusing      |

## License

MIT
