"""Smart Text Analyzer & Editor CLI (Code Olympics) — three modes, UTF-8 I/O, no deps."""
from collections import Counter
from datetime import datetime
import json
import re

VERSION = "1.0.0"; MODES = ["EDITOR", "ANALYZER", "FORMATTER"]
WEAK_VERBS = ["is","are","was","were","be","been","being","have","has","had","do","does","did"]
STOP_WORDS = set("a an the and or but if to of in on at by for with as from that this those these it it's its be have do not no yes you your we our they their he she his her was were been being are is had has did does than then so because into about over under out up down more most very can could should would will just also only".split())
FORMAL_WORDS = {"therefore","consequently","furthermore","moreover","however","nevertheless","thus","hence","notwithstanding","accordingly"}
CASUAL_WORDS = {"gonna","wanna","yeah","cool","awesome","basically","literally","kinda","sorta","ya","btw"}


class TextProcessor:
	def __init__(self):
		self.mode = "EDITOR"; self.text = ""; self.history = []; self.clipboard = ""; self.filename = None

	def switch_mode(self, new_mode: str) -> None:
		"""Switch mode if valid; log transition."""
		if new_mode in MODES:
			prev = self.mode
			self.mode = new_mode
			print(f"Mode switched: {prev} -> {self.mode}")
		else:
			print("Error: Invalid mode. Valid modes are:", ", ".join(MODES))

	def add_to_history(self) -> None:
		"""Push current text; keep last 10."""
		self.history.append(self.text)
		if len(self.history) > 10:
			self.history.pop(0)

	@staticmethod
	def _timestamp() -> str: return datetime.now().strftime("%Y%m%d_%H%M%S")

	@staticmethod
	def _tokenize_words(text: str): return re.findall(r"[A-Za-z']+", text.lower())

	@staticmethod
	def _count_syllables(word: str) -> int:
		"""Count vowel groups; discount final 'e'; min 1 (for Flesch)."""
		w = word.lower()
		groups = re.findall(r"[aeiou]+", w)
		count = len(groups)
		if w.endswith("e") and count > 1:
			count -= 1
		return max(1, count)

	def _ensure_text(self) -> bool:
		if not self.text:
			print("Error: No text to operate on. Please edit or load text first."); return False
		return True

	def _stats(self):
		words = self._tokenize_words(self.text)
		return {"chars": len(self.text), "words": len(words), "lines": 0 if not self.text else self.text.count("\n") + 1}

	def edit_text(self):
		"""Collect multi-line input until user types END."""
		print("Enter text (type END on a new line to finish). TIP: Current text will be replaced.")
		lines = []
		while True:
			try:
				line = input()
			except (EOFError, KeyboardInterrupt):
				print("\nInput interrupted; keeping partial text.")
				break
			if line.strip() == "END":
				break
			lines.append(line)
		self.add_to_history()
		self.text = "\n".join(lines)
		s = self._stats()
		print(f"Text updated: {s['chars']} chars, {s['words']} words, {s['lines']} lines.")

	def save_file(self):
		"""Save text (UTF-8); default name 'text_<timestamp>.txt'."""
		if not self._ensure_text():
			return
		name = input("Enter filename to save (leave blank for auto): ").strip()
		if not name:
			name = f"text_{self._timestamp()}.txt"
		try:
			with open(name, "w", encoding="utf-8") as f:
				f.write(self.text)
			self.filename = name
			print(f"Text saved successfully as '{name}' with {len(self.text)} characters.")
		except FileNotFoundError:
			print("Error: Invalid path or filename.")
		except OSError as e:
			print(f"Error: Could not save file. {e}")

	def load_file(self):
		"""Load UTF-8 text; replace current; store filename."""
		name = input("Enter filename to load: ").strip()
		if not name:
			print("Error: Please provide a filename to load.")
			return
		try:
			with open(name, "r", encoding="utf-8") as f:
				content = f.read()
			self.add_to_history()
			self.text = content
			self.filename = name
			s = self._stats()
			print(f"Loaded '{name}'. {s['chars']} chars, {s['words']} words, {s['lines']} lines.")
		except FileNotFoundError:
			print("Error: File not found.")
		except UnicodeDecodeError:
			print("Error: Unable to decode file with UTF-8. Ensure encoding is UTF-8.")
		except OSError as e:
			print(f"Error: Could not load file. {e}")

	def search_replace(self):
		"""Literal search/replace; report matches; update history."""
		if not self._ensure_text():
			return
		term = input("Search term: ").strip()
		if term == "":
			print("Error: Empty search term.")
			return
		repl = input("Replace with: ")
		pattern = re.escape(term)
		matches = len(re.findall(pattern, self.text))
		if matches == 0:
			print("No matches found.")
			return
		self.add_to_history()
		self.text = re.sub(pattern, repl, self.text)
		print(f"Replaced {matches} occurrence(s). New length: {len(self.text)} characters.")

	def undo(self):
		"""Restore most recent prior state (max 10)."""
		if not self.history:
			print("Nothing to undo.")
			return
		self.text = self.history.pop()
		s = self._stats()
		print(f"Undo successful. {s['chars']} chars, {s['words']} words, {s['lines']} lines.")

	def view_statistics(self):
		if not self._ensure_text(): return
		s = self._stats(); print(f"Statistics -> Characters: {s['chars']} | Words: {s['words']} | Lines: {s['lines']}")

	def _word_freq(self):
		words = [w for w in self._tokenize_words(self.text) if w not in STOP_WORDS]; return Counter(words)

	def word_frequency(self):
		if not self._ensure_text(): return
		freq = self._word_freq(); print("Top 10 most common words (excluding common stop words):")
		for w, c in freq.most_common(10): print(f"  {w}: {c}")
		print(f"Unique words: {len(freq)}")

	def readability_score(self):
		if not self._ensure_text(): return
		words = self._tokenize_words(self.text)
		sents = [s for s in re.split(r"[.!?]+", self.text) if s.strip()]
		syllables = sum(self._count_syllables(w) for w in words)
		W = len(words); S = len(sents); Y = syllables
		if W == 0 or S == 0:
			print("Error: Insufficient data (no words or sentences) for readability.")
			return
		score = 206.835 - 1.015 * (W / S) - 84.6 * (Y / W)
		if score >= 90: level = "Very Easy (5th grade)"
		elif score >= 80: level = "Easy (6th grade)"
		elif score >= 70: level = "Fairly Easy (7th grade)"
		elif score >= 60: level = "Standard (8-9th grade)"
		elif score >= 50: level = "Fairly Difficult (10-12th grade)"
		else: level = "Difficult (College level)"
		print(f"Flesch Reading Ease: {score:.2f} -> {level}")

	def sentence_complexity(self):
		if not self._ensure_text(): return
		words = self._tokenize_words(self.text)
		sents = [s for s in re.split(r"[.!?]+", self.text) if s.strip()]
		S = len(sents); W = len(words)
		if S == 0:
			print("Error: No sentences found for complexity analysis.")
			return
		avg = W / S
		msg = ("Recommendation: Sentences over 25 words are too long; consider splitting." if avg > 25
			else ("Recommendation: Under 10 words is concise; ensure clarity and flow." if avg < 10
			else "Recommendation: Sentence length appears balanced."))
		print(f"Average words per sentence: {avg:.2f}\n{msg}")

	def weak_verb_detection(self):
		if not self._ensure_text(): return
		words = self._tokenize_words(self.text)
		freq = Counter(w for w in words if w in WEAK_VERBS)
		if not freq:
			print("No weak verbs detected. Great job!")
		else:
			print("Weak verb usage:")
			for w, c in sorted(freq.items(), key=lambda x: (-x[1], x[0])):
				print(f"  {w}: {c}")
			print("TIP: Replace weak verbs with stronger action verbs to improve writing impact.")

	def tone_analysis(self):
		if not self._ensure_text(): return
		words = self._tokenize_words(self.text)
		f = sum(1 for w in words if w in FORMAL_WORDS)
		c = sum(1 for w in words if w in CASUAL_WORDS)
		score = f - c
		if score > 3: label = "Formal/Academic"
		elif score > 0: label = "Professional"
		elif score == 0: label = "Neutral"
		elif score > -3: label = "Conversational"
		else: label = "Casual/Informal"
		print(f"Tone analysis -> Formal: {f}, Casual: {c}, Score: {score} -> {label}")

	def vocabulary_diversity(self):
		if not self._ensure_text(): return
		words = self._tokenize_words(self.text)
		W = len(words)
		if W == 0:
			print("Error: No words to evaluate diversity.")
			return
		unique = len(set(words))
		pct = 100.0 * unique / W
		if pct > 70: note = "Excellent"
		elif pct >= 50: note = "Good"
		elif pct >= 30: note = "Moderate"
		else: note = "Limited"
		est_time = max(1, round(W / 200))
		print(f"Vocabulary diversity: {unique}/{W} = {pct:.1f}% -> {note}")
		print(f"Estimated reading time at 200 wpm: ~{est_time} minute(s)")

	def detect_passive_voice(self):
		"""Detect '(be verb) + past participle ed' patterns."""
		if not self._ensure_text(): return
		m = re.findall(r"\b(is|are|was|were|be|been|being)\s+\w+ed\b", self.text, re.IGNORECASE)
		print(f"Passive voice detected: {len(m)} instance(s)\nTIP: Convert to active voice for stronger writing" if m else "No passive voice detected!")

	def detect_overused_words(self):
		"""Flag words used >~2% (excl. stop words)."""
		if not self._ensure_text(): return
		words = [w for w in self._tokenize_words(self.text) if w not in STOP_WORDS]
		if not words: print("No signal words after stop-word filtering."); return
		freq = Counter(words); thr = len(words) / 50.0
		over = [(w, c) for w, c in freq.items() if c > thr]
		if over:
			print("Overused words (consider varying):")
			for w, c in sorted(over, key=lambda x: -x[1])[:10]: print(f"  {w}: {c} times ({100*c/len(words):.1f}%)")
		else: print("No notably overused words.")

	def keyword_density_analysis(self):
		"""SEO keyword density checker (exact match)."""
		if not self._ensure_text(): return
		keys = [k.strip().lower() for k in input("Enter keywords (comma-separated): ").lower().split(',') if k.strip()]
		if not keys: print("Error: No keywords provided."); return
		words = self._tokenize_words(self.text); total = len(words)
		print("Keyword Density Analysis:")
		for kw in keys:
			cnt = sum(1 for w in words if w == kw); den = (cnt/total*100) if total else 0
			print(f"  {kw}: {cnt} times = {den:.2f}% {'\u2713 Good' if 1 <= den <= 2 else '\u26A0 Adjust'}")

	def export_analysis_json(self):
		if not self._ensure_text(): return
		words = self._tokenize_words(self.text)
		sents = [s for s in re.split(r"[.!?]+", self.text) if s.strip()]
		W = len(words); S = len(sents)
		syllables = sum(self._count_syllables(w) for w in words)
		score = None
		if W and S:
			score = 206.835 - 1.015 * (W / S) - 84.6 * (syllables / W)
		data = {
			"timestamp": datetime.now().isoformat(timespec="seconds"),
			"version": VERSION,
			"mode": self.mode,
			"stats": self._stats(),
			"readability": {"flesch": None if score is None else round(score, 2), "words": W, "sentences": S, "syllables": syllables},
			"sentence_complexity": {"avg_words_per_sentence": None if S == 0 else round(W / S, 2)},
			"weak_verbs": dict(freq=Counter(w for w in self._tokenize_words(self.text) if w in WEAK_VERBS)),
			"tone": {"formal": sum(1 for w in words if w in FORMAL_WORDS), "casual": sum(1 for w in words if w in CASUAL_WORDS)},
			"vocab_diversity": None if W == 0 else round(100.0 * len(set(words)) / W, 1),
			"reading_time_minutes": max(1, round(W / 200)) if W else 0,
		}
		name = f"analysis_{self._timestamp()}.json"
		try:
			with open(name, "w", encoding="utf-8") as f:
				f.write(json.dumps(data, indent=2))
			print(f"Analysis exported to '{name}'.")
		except OSError as e:
			print(f"Error: Could not write JSON. {e}")

	def export_word_frequency_csv(self):
		if not self._ensure_text(): return
		freq = self._word_freq()
		name = f"word_frequency_{self._timestamp()}.csv"
		try:
			with open(name, "w", encoding="utf-8") as f:
				f.write("Word,Count\n")
				for w, c in freq.most_common(): f.write(f"\"{w.replace('\"','\"\"')}\",{c}\n")
			print(f"Word frequency exported to '{name}'.")
		except OSError as e:
			print(f"Error: Could not write CSV. {e}")


	def remove_extra_whitespace(self):
		if not self._ensure_text(): return
		self.add_to_history(); self.text = re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]+(?=\n)", "", re.sub(r"[ \t]+", " ", self.text)))
		print("Whitespace normalized: multiple spaces collapsed; blank lines limited to two.")

	def _capitalize_sentences(self, text: str) -> str:
		parts = re.split(r"([.!?]\s+)", text)
		out = []
		for i, p in enumerate(parts):
			if i % 2 == 0:
				s = p.lstrip()
				if not s:
					out.append(p)
					continue
				m = re.search(r"[A-Za-z]", s)
				if m:
					idx = m.start()
					s = s[:idx] + s[idx].upper() + s[idx + 1:]
				out.append(s)
			else:
				out.append(p)
		return "".join(out)

	def fix_capitalization(self):
		if not self._ensure_text(): return
		self.add_to_history()
		self.text = self._capitalize_sentences(self.text)
		print("Capitalization fixed: sentence starts capitalized.")

	def convert_case(self):
		if not self._ensure_text(): return
		print("Case options: 1) UPPER  2) lower  3) Title  4) Sentence")
		choice = input("Choose (1-4): ").strip()
		self.add_to_history()
		if choice == "1":
			self.text = self.text.upper(); msg = "Converted to UPPER CASE."
		elif choice == "2":
			self.text = self.text.lower(); msg = "Converted to lower case."
		elif choice == "3":
			self.text = self.text.title(); msg = "Converted to Title Case."
		elif choice == "4":
			self.text = self._capitalize_sentences(self.text.lower()); msg = "Converted to Sentence case."
		else:
			self.history.pop()  # revert history push for no-op
			print("Error: Invalid choice.")
			return
		print(msg)

	def remove_duplicate_lines(self):
		if not self._ensure_text(): return
		self.add_to_history()
		seen = set(); out = []
		for line in self.text.splitlines():
			if line not in seen:
				seen.add(line); out.append(line)
		removed = self.text.count("\n") + 1 - len(out) if self.text else 0
		self.text = "\n".join(out)
		print(f"Duplicate lines removed: {removed} (kept first occurrence of each unique line).")

	def sort_lines_alphabetically(self):
		if not self._ensure_text(): return
		self.add_to_history(); self.text = "\n".join(sorted(self.text.splitlines(), key=lambda s: s.lower()))
		print("Lines sorted alphabetically (case-insensitive).")


	def _header(self): print(f"\n=== Smart Text Analyzer & Editor v{VERSION} | Mode: {self.mode} ===")

	def _menu(self):
		if self.mode == "EDITOR": print("1 Edit Text  | 2 Save File  | 3 Load File  | 4 Search & Replace  | 5 Undo  | 6 View Statistics  |  0 Switch Mode  |  Q Quit")
		elif self.mode == "ANALYZER": print("1 Word Frequency  | 2 Readability  | 3 Sentence Complexity  | 4 Weak Verbs  | 5 Tone  | 6 Vocab Diversity  | 7 Export JSON  | 8 Export CSV  | 9 Passive Voice  | 10 Overused Words  | 11 Keyword Density  |  0 Switch Mode  |  Q Quit")
		else: print("1 Remove Extra Whitespace  | 2 Fix Capitalization  | 3 Convert Case  | 4 Remove Duplicate Lines  | 5 Sort Lines Alphabetically  |  0 Switch Mode  |  Q Quit")

	def _route(self, choice: str):
		try:
			if self.mode == "EDITOR":
				return {"1": self.edit_text, "2": self.save_file, "3": self.load_file, "4": self.search_replace, "5": self.undo, "6": self.view_statistics}[choice]()
			elif self.mode == "ANALYZER":
				return {"1": self.word_frequency, "2": self.readability_score, "3": self.sentence_complexity, "4": self.weak_verb_detection, "5": self.tone_analysis, "6": self.vocabulary_diversity, "7": self.export_analysis_json, "8": self.export_word_frequency_csv, "9": self.detect_passive_voice, "10": self.detect_overused_words, "11": self.keyword_density_analysis}[choice]()
			else:
				return {"1": self.remove_extra_whitespace, "2": self.fix_capitalization, "3": self.convert_case, "4": self.remove_duplicate_lines, "5": self.sort_lines_alphabetically}[choice]()
		except KeyError:
			print("Error: Invalid option for this mode.")

	def run(self):
		"""Main loop with safe input handling; never crashes."""
		print("Welcome to Smart Text Analyzer & Editor! Your multi-tool for text editing, analysis, and formatting.")
		while True:
			self._header(); self._menu()
			choice = input("Select an option: ").strip().upper()
			if choice == "Q": print("Goodbye! Thanks for using Smart Text Analyzer & Editor."); break
			if choice == "0":
				print("Select mode: 1 EDITOR  |  2 ANALYZER  |  3 FORMATTER")
				m = input("Choose (1-3): ").strip(); self.switch_mode({"1": "EDITOR", "2": "ANALYZER", "3": "FORMATTER"}.get(m, "INVALID")); continue
			try: self._route(choice)
			except Exception as e: print(f"Unexpected error handled: {e}")


if __name__ == "__main__":
	TextProcessor().run()