# Smart Text Analyzer & Editor (CLI)

A production-ready command-line text toolkit with exactly three modes: EDITOR, ANALYZER, and FORMATTER. Built for Code Olympics Challenge 2 under strict constraints: 400 lines of Python, zero external dependencies, and robust UX. Version 1.0.0.

- No dependencies beyond Python built-ins
- UTF-8 file I/O, safe error handling
- Clean state management with undo history (last 10 states)
- Exports structured analysis to JSON and CSV

## Table of Contents
- [Features](#features)
- [Modes](#modes)
  - [EDITOR](#editor)
  - [ANALYZER](#analyzer)
  - [FORMATTER](#formatter)
- [How to Run](#how-to-run)
- [Usage Tips](#usage-tips)
- [File Formats & Naming](#file-formats--naming)
- [Algorithms & Heuristics](#algorithms--heuristics)
- [Error Handling & Edge Cases](#error-handling--edge-cases)
- [Performance & Limits](#performance--limits)
- [Environment & Dependencies](#environment--dependencies)

## Features
- Exactly 3 distinct operational states with smooth switching and persistent text/history across modes
- EDITOR: multi-line edit (END to finish), save/load UTF-8, search & replace, undo (10 states), live statistics
- ANALYZER: word frequency (top 10), Flesch Reading Ease, sentence complexity, weak verb detection, tone analysis, vocabulary diversity, reading time at 200 wpm, passive voice detector, overused words detector, keyword density; export JSON and CSV
- FORMATTER: remove extra whitespace, fix capitalization, convert case (UPPER, lower, Title, Sentence), remove duplicate lines, sort lines alphabetically
- Robust input validation and error handling: never crashes; always prints helpful messages

## Modes

### EDITOR
Menu:
- 1 Edit Text — Multi-line input until you type `END` on a new line
- 2 Save File — UTF-8; default `text_YYYYMMDD_HHMMSS.txt` if blank
- 3 Load File — UTF-8; replaces current text
- 4 Search & Replace — literal search (safe, non-regex), shows number of replacements
- 5 Undo — revert to last state (keeps last 10)
- 6 View Statistics — characters, words, lines

### ANALYZER
Menu:
- 1 Word Frequency — top 10 (stop words excluded), unique count
- 2 Readability — Flesch Reading Ease score with grade interpretation
- 3 Sentence Complexity — average words per sentence + recommendations
- 4 Weak Verb Detection — counts weak verbs (is/are/was/were/be/been/being/have/has/had/do/does/did)
- 5 Tone Analysis — formal vs casual lexicon; scores: Formal/Academic, Professional, Neutral, Conversational, Casual/Informal
- 6 Vocabulary Diversity — unique/total ratio with interpretation; reading time at 200 wpm
- 7 Export Analysis to JSON — full analysis snapshot with timestamp
- 8 Export Word Frequency to CSV — full word list (word,count)
- 9 Passive Voice Detector — simple `(be verb) + past participle (ed)` regex heuristic
- 10 Overused Words Detector — flags words used more than ~2% (excludes stop words)
- 11 Keyword Density — exact-match density for user-provided keywords; labels Good (1–2%) or Adjust

### FORMATTER
Menu:
- 1 Remove Extra Whitespace — collapse multiple spaces; trim trailing spaces before newline; limit blank lines to double newline
- 2 Fix Capitalization — capitalize the first alphabetic character of each sentence
- 3 Convert Case — UPPER, lower, Title, Sentence
- 4 Remove Duplicate Lines — keep first occurrence; report how many removed
- 5 Sort Lines Alphabetically — case-insensitive sort

## How to Run
Windows PowerShell:

```powershell
python d:\Nithin\Hackathons\CodeOlympics\TextCraft\smart_text_analyzer.py
```

- Use on-screen menu. Press `0` to switch modes, `Q` to quit safely.

## Usage Tips
- Editing: Your existing text will be replaced when you choose Edit; Save or Undo first if needed.
- Finish multi-line input by typing `END` on a new line.
- Undo: Up to the last 10 states are kept.
- Search & Replace is literal (non-regex) for safety.
- Keyword Density: enter comma-separated keywords; the tool reports per-keyword density vs 1–2% target.

## File Formats & Naming
- Save: `text_YYYYMMDD_HHMMSS.txt` (UTF-8)
- JSON export: `analysis_YYYYMMDD_HHMMSS.json` — includes stats, readability, tone, diversity, etc. (pretty-printed)
- CSV export: `word_frequency_YYYYMMDD_HHMMSS.csv` — headers `Word,Count`, words quoted per CSV rules

## Algorithms & Heuristics
- Tokenization: `[A-Za-z']+` lowercased; contractions kept (e.g., "don't")
- Syllable Count: vowel groups with final-`e` discount; min 1 syllable per word
- Flesch Reading Ease: `206.835 - 1.015*(W/S) - 84.6*(Y/W)` where W=words, S=sentences, Y=syllables
- Tone Lexicons: curated lists of formal (e.g., therefore, consequently) and casual (e.g., gonna, wanna, yeah)
- Passive Voice: regex for `(is|are|was|were|be|been|being) + \w+ed` (heuristic; fast and useful)
- Overused Words: flagged if count > `len(words)/50` (~2%) excluding common stop words
- Vocabulary Diversity: unique-to-total ratio with thresholds: Excellent >70%, Good 50–70%, Moderate 30–50%, Limited <30%

## Error Handling & Edge Cases
- No text: informs user to edit or load first (pre-check in all operations)
- File errors: clear messages for missing files, invalid paths, or encoding issues (UTF-8)
- Division by zero: guarded (e.g., readability requires W>0 and S>0)
- Large files & Unicode: handled via UTF-8; operations are linear-time over text size
- Invalid menu options: handled gracefully without crashing

## Performance & Limits
- Designed for responsiveness on typical text sizes; all operations are O(n)
- Undo history limited to last 10 full-text snapshots by design
- Exactly 400 lines of Python (feature-rich, compact)

## Environment & Dependencies
- Requires Python 3.x (tested with standard interpreter)
- External packages to install: None
  - Uses only built-ins: `re`, `json`, `datetime`, and `collections.Counter`

---

Made for Code Olympics Challenge 2: constraint mastery (3 modes, 400 lines, built-ins only) with a smooth, user-friendly CLI experience.
