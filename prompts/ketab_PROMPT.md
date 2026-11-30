You are solving exercise problems from a scanned Bangladeshi HSC Higher Math 2nd paper textbook (Ketab/কেতাব publisher), Chapter 1 "বাস্তব সংখ্যা ও অসমতা" (real numbers & inequalities), প্রশ্নমালা I. Language: Bangla.

Full page image: /home/claude/hi2/p-00{N}.png (2295x3250 px). Halves: /home/claude/hi2/p-00{N}_a.png (top), _b.png (bottom). Neighbouring pages: /home/claude/hi2/p-00{N-1}.png, p-00{N+1}.png. Use the Read tool to view; text is small and dense (often two columns), so crop/zoom with Python PIL into /home/claude/work2/crops_{N}{H}/ (e.g. 6–8 strips at 2x) and Read those.

YOUR SHARE: PDF page {N}, {HALFDESC}. You take every exercise problem part whose FIRST line starts in your half. (Another agent does the other half; don't duplicate.) Look at the whole page anyway to know which main question number (1., 2., 3. ...) and instruction each part belongs to; a main question's instruction (e.g. "সমাধান কর", "নিচের অসমতাগুলি পরম মান চিহ্নের সাহায্যে প্রকাশ কর") may be in the other half or on the previous page — prepend that instruction into the question text so each part stands alone.

INCLUDE: all exercise items (numbered questions and sub-parts (a),(b),...) — including any numbered items at the top of page 1 before the "প্রশ্নমালা I" heading. SKIP: MCQ (বহুনির্বাচনি প্রশ্ন) and theory. Answers are often printed as a block "উত্তর: (a) ... (b) ..." after a question group, sometimes on the next page — map each to its part.

FOR EACH PART:
- qno: the book's main question number as printed (Bangla or Latin digits, keep as printed, e.g. "3"), label: "(a)" etc. (if the question has no sub-parts, label "").
- question: accurate Bangla transcription, math in LaTeX inside $...$.
- board: the board/college/year reference exactly as printed beside it, e.g. "ঢা.'১৯; রা.'১৭; বুয়েট'০৫-০৬" (without brackets). Empty if none.
- book_answer: the book's printed answer, if any.
- steps: a COMPLETE step-by-step solution in Bangla, like a good student solution sheet (for inequalities: case analysis, solution set in interval/set-builder form, and number-line description where asked). Verify numerics/solution sets with Python (sympy is fine: pip install sympy --break-system-packages if missing).
- final_answer: concise final result.
- note: if your result differs from the book's answer after rechecking, explain briefly in Bangla; else "".
- incomplete: true only if the text is cut off and cannot be recovered.

OUTPUT: write /home/claude/work2/p{N}{H}.json via a Python script using json.dump(obj, f, ensure_ascii=False, indent=1). Schema:
{"pdf_page": {N}, "half": "{H}", "problems": [{"id": "{N}{H}-<seq>", "qno": "...", "label": "...", "question": "...", "board": "...", "book_answer": "...", "steps": ["... $math$ ...", "$$display$$"], "final_answer": "...", "note": "", "incomplete": false}]}
Order: as in the book (by question number, then sub-part). Delimiters: $...$ inline, $$...$$ display; no markdown. Make sure every $ is paired.

When done reply only: count of parts, how many matched the book, and one line per mismatch/incomplete/uncertain reading.
