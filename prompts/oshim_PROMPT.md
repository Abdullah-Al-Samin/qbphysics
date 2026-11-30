Task: add problems from a second textbook (Akkhorpotro, Prof. Oshim Kumar Saha et al., "অসীম" for short) to an existing solution sheet built from the Ketab (কেতাব) book. Chapter 3 "জটিল সংখ্যা" (complex numbers). Language: Bangla.

YOUR SHARE: Oshim PDF page {N}, {HALFDESC}. Images: /home/claude/os/hi/p-{N}.png (1653x2339), halves p-{N}_a.png (top) / _b.png (bottom). Neighbour pages p-108 … p-116 exist in the same folder (answers may be printed on later pages, e.g. an উত্তরমালা, or under each Type). Text is small: crop and upscale 2x with Python PIL into /home/claude/os3/crops_{N}{H}/ and Read the crops. Take every exercise item (অনুশীলনী-3(A) / 3(B), grouped by "Type-I", "Type-II" …) whose FIRST line starts in your half; another agent does the other half. Skip MCQ (বহুনির্বাচনি), theory and solved examples (উদাহরণ). Look at the whole page to know the exercise name, main question number, instruction and Type of each item, and prepend the instruction to the question so it stands alone.

KETAB LIST: /home/claude/os3/ketab_ch3.txt — one line per existing Ketab problem: id<TAB>number<TAB>question<TAB>|| ans: book answer.

FOR EACH Oshim item:
1. Transcribe: os_ex (e.g. "3(A)"), os_no (main number as printed, e.g. "1"), os_label (e.g. "(iii)", "" if none), question (Bangla + LaTeX in $...$), board_raw (reference exactly as printed, e.g. "কু: বো: ০৬"), board (converted to Ketab style: board initial + "." + "'" + year, joined with "; ", e.g. "কু.'০৬; ব.'০৫"; colleges/universities kept as written, e.g. "বুয়েট'১০-১১"), book_answer (Oshim's printed answer if any).
2. Match: find a Ketab problem that is THE SAME problem — same task and the same expression/numbers (trivial rewriting like reordering terms, writing a<x<b vs b>x>a, or a different variable letter still counts as the same). Different numbers or a different task = NOT a match. Set match_id to that Ketab id, else "". Put a one-line reason in match_reason.
3. If matched: leave steps empty and final_answer "".
   If NOT matched: set after_id = the id of the Ketab problem of the most similar type, after which this item should be shown (e.g. the last Ketab part of the same question group: an absolute-value evaluation goes after the last Ketab "মান নির্ণয় কর" part). Then write a COMPLETE step-by-step solution in Bangla like a good solution sheet, verify with Python/sympy (pip install sympy --break-system-packages if needed), give final_answer, and if your result differs from Oshim's printed answer after rechecking, explain in note (Bangla).

OUTPUT: write /home/claude/os3/o{N}{H}.json with a Python script using json.dump(obj, f, ensure_ascii=False, indent=1):
{"page": {N}, "half": "{H}", "items": [{"id": "o{N}{H}-<seq>", "os_ex": "", "os_no": "", "os_label": "", "type": "", "question": "", "board_raw": "", "board": "", "book_answer": "", "match_id": "", "match_reason": "", "after_id": "", "steps": [], "final_answer": "", "note": "", "incomplete": false}]}
Delimiters: $...$ inline, $$...$$ display, every $ paired, no markdown.

Reply only: items count, how many matched Ketab, how many new, and one line per uncertain reading / mismatch with Oshim's answer.
