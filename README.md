# সমাধান খাতা — Toolkit

এটি HSC Higher Math 2nd Paper এর সমাধান সাইট (repo `hscmath`) বানানোর পুরো সিস্টেম।
নতুন বিষয়ের (যেমন Physics) সাইট বানাতে এটা কপি করে বদলে নাও।

> Repo টা **private** রাখো। বইয়ের কনটেন্টের নমুনা এতে আছে।
> পাসওয়ার্ড কোথাও রাখা নেই। শুধু build এর সময় env var দিয়ে দাও।

## ফাইল

| ফাইল | কাজ |
|---|---|
| `build_site.py` | সব agent JSON একসাথে করে। Oshim merge, dedupe, ★ (২+ বোর্ড), errors list। KaTeX prerender চালায়, তারপর `solution2/index.html` + `solution2/data/chN.json` লেখে |
| `template4.html` | পুরো UI: হোম, chapter menu, প্রশ্ন menu, unlock, ★/আমার তালিকা/সাল দেওয়া/book filter, ত্রুটি view, progress code, collapsible menu। `Store` adapter থেকে পরে database যোগ করা যাবে |
| `gate.html` | পাসওয়ার্ড overlay (AES-256-GCM, PBKDF2 250k)। `make_netlify.py` এটা inject করে |
| `make_netlify.py` | `solution2` থেকে encrypted Netlify copy বানায়। চালাও: `SITE_PASSWORD='...' python3 -I make_netlify.py` |
| `netlify.toml` | publish `.`, `/data/*` immutable cache (URL এ `?v=build` থাকে), noindex |
| `kt/prerender.js` | node + katex: `$...$` আগেই HTML এ render করে, font data URI তে। `cd kt && npm install` |
| `kt/chk.js`, `kt/finderr.js` | KaTeX error / ভুল ধরার script |
| `kt/t8.js` | jsdom test: ভুল পাসওয়ার্ড আটকায় কিনা, ঠিকটা দিলে chapter load হয় কিনা |
| `prompts/ketab_PROMPT.md` | প্রতি অর্ধেক পৃষ্ঠার জন্য subagent prompt (মূল বই) |
| `prompts/oshim_PROMPT.md` | দ্বিতীয় বইয়ের prompt: মিল থাকলে match, না থাকলে solve করে `after_id` |
| `sample/` | আউটপুট JSON এর নমুনা |

Script গুলোতে path `/home/claude/...` hardcode করা আছে। নতুন কাজে উপরের দিকে বদলে নিও।

## Workflow

1. PDF পৃষ্ঠাগুলোকে PNG করো, প্রতিটা পৃষ্ঠা উপর/নিচ দুই ভাগে crop করো (`crops_Na`, `crops_Nb`)।
2. প্রতি অর্ধেক পৃষ্ঠার জন্য একটা করে subagent একসাথে চালাও। আউটপুট যাবে `workK/pNa.json`, যার রূপ `{pdf_page, half, problems:[...]}`।
   প্রতিটা problem এ থাকে: `id, qno, label, question, board, book_answer, steps[], final_answer, note, incomplete`।
3. Rate limit লাগলে SendMessage দিয়ে ঐ agent ই আবার চালু করো।
4. দ্বিতীয় বই: `osK/oNa.json`। প্রতিটা item হয় `match` (Ketab এর id দিয়ে, শুধু ট্যাগ + বোর্ড যোগ হয়) অথবা নতুন সমাধান, সাথে `after_id`।
5. `build_site.py` এর `CHAPTERS` / `OSHIM` / `ERRORS` এ নতুন chapter যোগ করো, তারপর `python3 -I build_site.py`।
6. `SITE_PASSWORD=... python3 -I make_netlify.py`, তারপর site repo তে commit + push করো। Netlify নিজেই deploy করে।

## Physics এর জন্য যা বদলাতে হবে

- সৃজনশীল প্রশ্ন: উদ্দীপক + ক/খ/গ/ঘ। `stem` field যোগ করো, আর `label` এ ক/খ/গ/ঘ রাখো।
- চিত্রওয়ালা উদ্দীপক: crop করা ছবি `img` হিসেবে রাখো (base64 অথবা `data/img/`)।
- উত্তরে SI একক বাধ্যতামূলক। জ্ঞানমূলক/অনুধাবনমূলক অংশে steps এর বদলে ছোট লিখিত উত্তর দাও।
