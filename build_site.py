import json, glob, re, subprocess

BN = str.maketrans('০১২৩৪৫৬৭৮৯', '0123456789')
CHAPTERS = [
    dict(id='ch1', no=1, title='বাস্তব সংখ্যা ও অসমতা', short='বাস্তব সংখ্যা ও অসমতা', section='প্রশ্নমালা I', dir='work2', trim_first='p1a.json'),
    dict(id='ch2', no=2, title='যোগাশ্রয়ী প্রোগ্রাম', short='যোগাশ্রয়ী প্রোগ্রাম', section='প্রশ্নমালা II', dir='work3', trim_first=None),
    dict(id='ch3', no=3, title='জটিল সংখ্যা', short='জটিল সংখ্যা', section='প্রশ্নমালা III', dir='work4', trim_first=None),
    dict(id='ch4', no=4, title='বহুপদী ও বহুপদী সমীকরণ', short='বহুপদী', section='প্রশ্নমালা IV', dir='work5', trim_first=None),
    dict(id='ch5', no=5, title='দ্বিপদী বিস্তৃতি', short='দ্বিপদী', section='প্রশ্নমালা V A ও V B', dir='work6', trim_first=None),
    dict(id='ch6', no=6, title='কণিক', short='কণিক', section='প্রশ্নমালা VI A, VI B ও VI C', dir='work7', trim_first=None),
    dict(id='ch7', no=7, title='বিপরীত ত্রিকোণমিতিক ফাংশন ও ত্রিকোণমিতিক সমীকরণ', short='বিপরীত ত্রিকোণমিতি', section='প্রশ্নমালা VII A ও VII B', dir='work8', trim_first=None),
    dict(id='ch8', no=8, title='স্থিতিবিদ্যা', short='স্থিতিবিদ্যা', section='প্রশ্নমালা VIII A, VIII B ও VIII C', dir='work9', trim_first=None),
]
OSHIM = {'ch1': '/home/claude/os/o[0-9]*[ab].json', 'ch3': '/home/claude/os3/o[0-9]*[ab].json', 'ch4': '/home/claude/os4/o[0-9]*[ab].json', 'ch5': '/home/claude/os5/o[0-9]*[ab].json', 'ch6': '/home/claude/os6/o[0-9]*[ab].json', 'ch7': '/home/claude/os7/o[0-9]*[ab].json'}


ERRORS = {
 'ch1': [
  dict(qno='8', label='(b)', kind='বইয়ের উত্তর ভুল', text="প্রশ্নে ছাপা $3x^2-5x-8>0$, কিন্তু বইয়ের উত্তর (x>1 অথবা x<-8/3) আসলে 3x²+5x−8>0 এর। ছাপা প্রশ্ন অনুযায়ী সঠিক উত্তর: x<−1 অথবা x>8/3।".replace('$','')),
  dict(qno='10', label='(b)', kind='বইয়ের উত্তর ভুল', text='বইয়ে ≤ চিহ্ন দিয়ে বদ্ধ ব্যবধি দেওয়া, কিন্তু দুই প্রান্তবিন্দুতে হর শূন্য হয়ে যায়। সঠিক উত্তর খোলা ব্যবধি: −3/2 < x < −3/5।'),
  dict(qno='18', label='(c)', kind='বইয়ের উত্তর ভুল', text='বইয়ের উত্তর (Inf S = 1/15, Sup S = 1) 15x²−16x+1 এর জন্য প্রযোজ্য। প্রশ্নে ছাপা 5x²−16x+3 অনুযায়ী S = (1/5, 3), তাই Inf S = 1/5, Sup S = 3।'),
  dict(qno='18', label='(a)', kind='প্রশ্নে ছাপার ভুল', text='প্রশ্নে x ≠ −1/3 ছাপা, কিন্তু হর শূন্য হয় x = −1/2 তে এবং বইয়ের উত্তরও −1/2 ধরে করা। উত্তর মিলেছে।'),
  dict(qno='12', label='(a)', kind='অস্পষ্ট লেখা', text="পাতার ডান কিনারা কাটা, তাই বোর্ডের সাল (রা.'০২; ব.'১৫) পুরো নিশ্চিত নয়। ১৩(c) ও ১৩(f) এর বোর্ড সালের ক্ষেত্রেও একই কথা।"),
  dict(qno='', label='', kind='বাদ দেওয়া অংশ', text='প্রশ্নমালা I এর শিরোনামের আগে থাকা ৫–৯ নম্বর সূত্রগুলো তত্ত্ব অংশ মনে হয়েছে, তাই অনুশীলনীতে রাখা হয়নি।'),
  dict(id='ch1:os-o42a-8', qno='', label='', kind='দুই বইয়ে পার্থক্য', text='অসীম 1(B)·2(i): (x+2)(x+3/4) ≥ 0, আর কেতাব ৮(a): (x+2)(4x−3) ≥ 0। চিহ্ন আলাদা, তাই আলাদা প্রশ্ন হিসেবে রাখা হয়েছে। কোনো একটি বইয়ে ছাপার ভুল হতে পারে।'),
  dict(id='ch1:os-o38a-13', qno='', label='', kind='দুই বইয়ে পার্থক্য', text="অসীম 1(A)·2(iii): |x−3| ≤ 7, আর কেতাব ৩(c): |x−3| < 7। সম্ভবত একই বোর্ড প্রশ্ন (কু.'০৫), চিহ্ন আলাদা ছাপা। আলাদা প্রশ্ন হিসেবে রাখা হয়েছে।"),
  dict(id='ch1:os-o40a-3', qno='', label='', kind='দুই বইয়ে পার্থক্য', text='অসীম 1(A)·10(vii) এ ≤ 0, কেতাব ৬(b) তে < 0। তাই আলাদা প্রশ্ন হিসেবে রাখা হয়েছে।'),
  dict(id='ch1:os-o39a-1', qno='', label='', kind='দুই বইয়ে পার্থক্য', text='অসীম 1(A)·6(i): |x| ≤ 4, আর কেতাব ৪(g): |x| < 4। আলাদা প্রশ্ন হিসেবে রাখা হয়েছে।'),
  dict(id='ch1:os-o38a-8', qno='', label='', kind='অস্পষ্ট লেখা', text='অসীম 1(A)·1(viii) এর শেষ অংশ ঝাপসা। বইয়ের উত্তর 7 মেলে এভাবে পড়া হয়েছে: ||−9a|−|11a−2a|−7|।'),
 ],
 'ch2': [
  dict(qno='3', label='(d)', kind='প্রশ্ন ও উত্তরে ভুল', text='প্রশ্নে ছাপা x ≥ 9 এবং x + y ≤ 6 একসাথে সত্য হতে পারে না। তাই x ≥ 0 ধরে সমাধান করা হয়েছে: z_min = −2 (2, 0) বিন্দুতে। বইয়ের উত্তর z_min = 16 ও ভুল, কারণ (2, 2) বিন্দুতে z = 2।'),
  dict(qno='5', label='(e)', kind='প্রশ্ন অসম্পূর্ণ', text='বইয়ে শুধু F₁/F₂ এর তালিকা ছাপা, কোনো প্রশ্ন বা উত্তর নেই। অন্য অংশের মতো "সর্বনিম্ন খরচ কত?" ধরে সমাধান করা হয়েছে।'),
  dict(qno='4', label='(a)', kind='প্রশ্ন নম্বর অনুমান', text='বইয়ে এই শব্দ-সমস্যাগুলোর (ফল বিক্রেতা, কাপ-প্লেট ইত্যাদি) আগে কোনো প্রশ্ন নম্বর ছাপা নেই। প্রশ্ন ৩ এর পরে আসায় "৪" ধরা হয়েছে।'),
  dict(qno='4', label='(f)', kind='একাধিক সঠিক উত্তর', text='২টি কাপ ও ২২টি প্লেট (মোট ২৪টি) বইয়ের উত্তর ঠিক, কিন্তু ১টি কাপ ও ২৩টি প্লেটেও মোট ২৪টি হয়।'),
  dict(qno='4', label='(g)', kind='একাধিক সঠিক উত্তর', text='Z = x + y একটি পুরো ধার বরাবর সর্বোচ্চ। (1000, 2000) বিন্দুটি বইয়ের উত্তরের সাথে মিলিয়ে নেওয়া হয়েছে।'),
  dict(qno='5', label='(g)', kind='একাধিক সঠিক উত্তর', text='Z = x + 3y রেখা x + 3y = 6 সীমাবদ্ধতার সমান্তরাল, তাই (3, 1) থেকে (6, 0) পর্যন্ত রেখাংশের সব বিন্দুতে Z_min = 6। বইয়ে এখানে Y এর একক "কেজি" লেখা, তালিকায় "একক"।'),
  dict(qno='4', label='(e)', kind='প্রশ্নে ছাপার ভুল', text='বইয়ে "টিলিভিশন" ছাপা (টেলিভিশন হবে)। প্রশ্নটি ছাপা অনুযায়ী রাখা হয়েছে।'),
  dict(qno='2', label='(o)', kind='প্রশ্নে ছাপার ভুল', text='বইয়ে f(x), g(x) লেখা, কিন্তু ফাংশন দুটি x ও y দুটিরই। মান বসালে শর্ত দাঁড়ায় x − y ≥ −2 ও x + y ≤ 4, সর্বোচ্চ মান 7।'),
  dict(qno='2', label='(d)', kind='অস্পষ্ট লেখা', text="স্ক্যানে বোর্ডের রেফারেন্স (কু.'০৯) ঝাপসা।"),
 ],
 'ch3': [
  dict(qno='17', label='(c)', kind='বইয়ের উত্তর ভুল', text='বইয়ে ±√3(1−i) দেওয়া, কিন্তু এর বর্গ −6i হয়। সঠিক উত্তর ±√3(1+i)।'),
  dict(qno='17', label='(h)', kind='বইয়ের উত্তর ভুল', text='বইয়ে −6i দেওয়া। z² = −5−12i, তাই সঠিক উত্তর Im(z²) = −12।'),
  dict(qno='18', label='(d)', kind='প্রশ্নে ছাপার ভুল', text='ছাপা সংখ্যা দিয়ে বইয়ের উত্তর (−π/3, 5π/6) আসে না। z₁ = 8+8√3i হলে উত্তর −π/3 ও 2π/3 হয়। তাছাড়া দুই বর্গমূলের আর্গুমেন্ট π ব্যবধানে থাকার কথা, তাই 5π/6 ও ছাপার ভুল মনে হয়।'),
  dict(qno='6', label='(c)', kind='বইয়ের উত্তর ভুল', text='বইয়ের উত্তরে বন্ধনীর ভিতরে "−" চিহ্ন আছে, যা 1−i এর বর্গমূল। 1+i এর জন্য সঠিক: ±(1/√2){(√2+1)^{1/2} + i(√2−1)^{1/2}}।'),
  dict(qno='7', label='(h)', kind='বইয়ের উত্তর অসম্পূর্ণ', text='চতুর্থ মূল চারটি: ±√6(1±i)। বইয়ে সামনের ± বাদ পড়েছে।'),
  dict(qno='12', label='(e)', kind='বইয়ের উত্তর শর্তসাপেক্ষ', text='ক্ষেত্রফল আসলে ½|z|²। বইয়ের উত্তর ½ কেবল |z| = 1 হলে ঠিক।'),
  dict(qno='17', label='(j)', kind='প্রশ্নে ছাপার ভুল', text='|2+√3 i| = √7 ≠ 1, তাই এটি ঠিক e^{iθ} হতে পারে না। re^{iθ} ধরে প্রমাণ করা হয়েছে; tanθ = √3/2 ফলাফল ঠিক থাকে।'),
  dict(qno='5', label='(q)', kind='বইয়ের উত্তর শর্তসাপেক্ষ', text='বইয়ের প্রথম রূপ ±(1/√2)(√(1+cosθ)+i√(1−cosθ)) শুধু sinθ ≥ 0 হলে ঠিক। দ্বিতীয় রূপ ±(cos θ/2 + i sin θ/2) সব θ এর জন্য ঠিক।'),
  dict(id='ch3:os-o110b-4', qno='', label='', kind='অসীম বইয়ে ছাপার ভুল', text='অসীম 3(A)·9(vi): |z+6|+|z−2| = 6 এর কোনো সঞ্চারপথ নেই, কারণ বিন্দু দুটির দূরত্ব 8 > 6। অসীমের উত্তর |z+2|+|z−2| = 6 এর সাথে মেলে, সেটি ধরে সমাধান দেখানো হয়েছে।'),
  dict(id='ch3:os-o111a-2', qno='', label='', kind='অসীম বইয়ে ছাপার ভুল', text='অসীম 3(A)·11(vi): (z+i)(x+iy) = 1+3i ছাপা, কিন্তু বইয়ের উত্তর x=1, y=1 মেলে (2+i)(x+iy) = 1+3i হলে। সেভাবে সমাধান করা হয়েছে।'),
 ],
 'ch4': [
  dict(qno='15', label='(f)', kind='প্রশ্নে ছাপার ভুল', text='কেতাবে ছাপা x⁴−9x³+47x−20 = 0 এর মূল 3−i নয়। অসীম কুমার সাহার বইয়ে একই প্রশ্ন x⁴−9x³+30x²−42x+20 = 0 হিসেবে ছাপা। সেটি ধরে সমাধান করা হয়েছে: অপর মূল 3+i, 1, 2।'),
  dict(qno='17', label='(e)', kind='প্রশ্নে ছাপার ভুল', text='ছাপা 32x³−48x²+22x+3 = 0 এর মূলগুলো সমান্তর প্রগমনে নেই। অসীম বইয়ে −3 ছাপা; 32x³−48x²+22x−3 = 0 ধরে মূল 1/4, 1/2, 3/4।'),
  dict(qno='19', label='(d)', kind='প্রশ্নে ছাপার ভুল', text='ছাপা 3x³+7x²−9 = 0 এর কোনো দুই মূলের অনুপাত 1:2 নয়। ধ্রুবপদ −4 হলে (x+1)(x+2)(3x−2) = 0, মূল −1, −2, 2/3; সেভাবে সমাধান করা হয়েছে।'),
  dict(qno='3', label='(k)', kind='অস্পষ্ট লেখা', text='৩(k)(ii) ছাপা অনুযায়ী (aα²+b)⁻¹ ধরে সমাধান করা হয়েছে। যদি (aα+b)⁻¹ বোঝানো হয়, উত্তর b/(ac)।'),
  dict(qno='', label='', kind='উত্তর মেলানো যায়নি', text='এই অধ্যায়ে কেতাব ও অসীম দুই বইয়েই উত্তর ছাপা নেই। তাই সব উত্তর Python (sympy) দিয়ে যাচাই করা হয়েছে, বইয়ের সাথে মেলানো যায়নি।'),
 ],
 'ch5': [
  dict(qno='A5', label='(f)(v)', kind='বইয়ের উত্তর ভুল', text='(x³ − 1/x⁶)¹⁵ এর ধ্রুব পদ r = 5 তে, মান (−1)⁵·¹⁵C₅ = −3003। বইয়ে চিহ্ন বাদ দিয়ে 3003 দেওয়া।'),
  dict(qno='B8', label='(i)', kind='প্রশ্নে ছাপার ভুল', text='xʳ এর সহগ ½(1 − 1/3ʳ⁺¹) হবে; প্রশ্নে 3ⁿ⁺¹ ছাপা।'),
  dict(qno='B3', label='(a)', kind='প্রশ্নে ছাপার ভুল', text='বিস্তৃতিটি বৈধ হওয়ার আসল শর্ত |x| < 8; প্রশ্নে শুধু x < 8 লেখা।'),
  dict(qno='B7', label='(c)', kind='প্রশ্নে ছাপার ভুল', text='বইয়ে (−1) ছাপা, সম্ভবত (−1)ⁿ বোঝানো হয়েছে। দুইভাবেই ধারাটি অপসারী।'),
  dict(qno='', label='', kind='উত্তর মেলানো যায়নি', text='প্রশ্নমালা V B (B১–B১০) এর উত্তর কেতাবে ছাপা নেই। এই অংশের উত্তর Python (sympy) দিয়ে যাচাই করা হয়েছে।'),
 ],
 'ch6': [
  dict(qno='A2', label='(g)', kind='বইয়ের উত্তর ভুল', text='সঠিক সমীকরণ 16x²+24xy+9y²−94x−158y+324 = 0; বইয়ে −24xy ও −142y ছাপা।'),
  dict(qno='A4', label='(e)', kind='বইয়ের উত্তর অসম্পূর্ণ', text='প্রশ্নে উপকেন্দ্রিক লম্বের দৈর্ঘ্য চাওয়া, বইয়ে শুধু সমীকরণ দেওয়া। দৈর্ঘ্য 4 একক।'),
  dict(qno='A6', label='(b)', kind='বইয়ের উত্তর ভুল', text='বইয়ের (x−4)² = −8(y+3) বিন্দু (−4,−7) দিয়ে যায় না। সঠিক: (x−4)² = −16(y+3)।'),
  dict(qno='A21', label='(g)', kind='বইয়ের উত্তর ভুল', text='মূলবিন্দুতে ঢাল 4/3, তাই কোণ tan⁻¹(4/3) ≈ 53.13°; বইয়ে tan⁻¹(4/5)।'),
  dict(qno='A24', label='(b)', kind='বইয়ের উত্তর ভুল', text='(2, ±4√3) বিন্দুটি y² = 8x এর উপর নেই। SP = x+2 = 8 থেকে সঠিক উত্তর (6, ±4√3)।'),
  dict(qno='A17', label='', kind='বইয়ের উত্তর অসম্পূর্ণ', text='বইয়ের √3y = ±(x+3) ছাড়াও x = 0 একটি সাধারণ স্পর্শক (মূলবিন্দুতে দুটি বক্ররেখাকেই স্পর্শ করে)।'),
  dict(qno='B7', label='(n)', kind='বইয়ের উত্তর ভুল', text='ধ্রুবপদ −12668 হবে (328 − 114² = −12668); বইয়ে −12994 ছাপা, তাতে শীর্ষ (3,4) বক্ররেখায় পড়ে না।'),
  dict(qno='B12', label='(e)', kind='বইয়ের উত্তর ভুল', text='বইয়ের উত্তরটি পরাবৃত্ত (নিরূপক শূন্য), উপবৃত্ত নয়। সঠিক সমীকরণ সমাধানে দেওয়া।'),
  dict(qno='B12', label='(g)', kind='বইয়ের উত্তর ভুল', text='বইয়ের সমীকরণ উপকেন্দ্র-দিকাক্ষ শর্ত মানে না। সঠিক: 175x²+175y²−50xy−340x−740y+484 = 0।'),
  dict(qno='B17', label='(b)', kind='বইয়ের উত্তর ভুল', text='16 m হলো রাস্তার প্রস্থ, টানেলের মুখ নয়। তাই মুখের প্রস্থ 2a = 80/3 ≈ 26.67 m; বইয়ের 9.6 m ভুল।'),
  dict(qno='B18', label='(b)', kind='বইয়ের উত্তর ভুল', text='বইয়ের উত্তরে উপকেন্দ্রিক লম্ব 8/3 হয়, 8 নয়। সঠিক: 4(x+1)²/81 + (y−2)²/18 = 1।'),
  dict(qno='B19', label='(b)', kind='বইয়ের উত্তর ভুল', text='AA′ = 8 মানে a = 4; সঠিক: (x−6)²/16 + (y−3)²/7 = 1। বইয়ে a² = 64 ধরা।'),
  dict(qno='C2', label='(a)', kind='বইয়ের উত্তর ভুল', text='সঠিক অসীমতট √3y = ±(x−1); বইয়ে y = ±√3(x−1)।'),
  dict(qno='C2', label='(c)', kind='বইয়ের উত্তর ভুল', text='কেন্দ্র (2,1), তাই উপকেন্দ্রিক লম্ব x−5 = 0 ও x+1 = 0; বইয়েরটি +16x হলে ঠিক হতো।'),
  dict(qno='C3', label='(c)', kind='বইয়ের উত্তর ভুল', text='সঠিক সমীকরণ 9x²−16y²−36x+32y−124 = 0; বইয়ে −32y।'),
  dict(qno='C4', label='(h)', kind='বইয়ের উত্তর ভুল', text='উপকেন্দ্র (±5,0), e = √5 থেকে x²/5 − y²/20 = 1। বইয়ের উত্তরে e = 5√5 হয়।'),
  dict(qno='C6', label='(a)', kind='বইয়ের উত্তর ভুল', text='দুই বিন্দুর কোণ অদলবদল: (−13, 65/12) এর জন্য 202.62°, (−13, −65/12) এর জন্য 157.38°।'),
  dict(qno='C6', label='(b)', kind='বইয়ের উত্তর ভুল', text='(−4, 10/3) এর জন্য 306.87° (বা −53.13°), (−4, −10/3) এর জন্য 126.87°। 233.13° কোনো বিন্দুর সাথেই মেলে না।'),
  dict(id='ch6:os-o275a-12', qno='', label='', kind='অসীম বইয়ের উত্তর ভুল', text='অসীম 6(B)·6(vii): বইয়ের সমীকরণটি উপবৃত্তই নয়। সঠিক: 91x²+84y²−24xy+406x−392y+799 = 0।'),
  dict(id='ch6:os-o258a-11', qno='', label='', kind='অসীম বইয়ের উত্তর ভুল', text='অসীম 6(A)·12(ii): প্রশ্নে পরাবৃত্তের সমীকরণ চাওয়া, বইয়ে দিকাক্ষ x−y+8 = 0 দেওয়া। সঠিক: (x+y)²−16x+16y−64 = 0।'),
  dict(id='ch6:os-o277a-5', qno='', label='', kind='দুই বইয়ে পার্থক্য', text="একই বোর্ড প্রশ্ন (ব.'১১): কেতাব B৬(a) তে 'উপকেন্দ্রিক লম্ব = ক্ষুদ্র অক্ষের অর্ধেক' (e = √3/2), অসীম 6(B)·14(vii) এ 'বৃহৎ অক্ষের অর্ধেক' (e = 1/√2)। কোন বইয়ে ছাপার ভুল তা নিশ্চিত নয়, তাই দুটিই রাখা হয়েছে।"),
 ],
 'ch7': [
  dict(qno='A3', label='(f)', kind='প্রশ্ন অসম্পূর্ণ', text='স্ক্যানে পাতার উপরের লাইন কেটে গেছে, প্রশ্নটি পড়া যায় না।'),
  dict(qno='A11', label='(b)', kind='প্রশ্ন অসম্পূর্ণ', text='পাতায় শুধু চিত্রটি আছে, প্রশ্নের লেখা কেটে গেছে।'),
  dict(qno='A12', label='(i)', kind='বইয়ের উত্তর ভুল', text='বইয়ে x = ±1/√3; কিন্তু x = −1/√3 বসালে দুই পক্ষ মেলে না। শুধু x = 1/√3 সঠিক।'),
  dict(qno='A4', label='(c)', kind='বইয়ের উত্তর শর্তসাপেক্ষ', text='মুখ্য মানে secθ − cosecθ = −4/3 হয়, +4/3 নয়; বর্গ করার সময় চিহ্ন হারিয়ে যায়।'),
  dict(qno='B4', label='(l)', kind='বইয়ের উত্তর অসম্পূর্ণ', text='cos x = 1 ও একটি মূল, তাই পূর্ণ উত্তর 2nπ, 2nπ ± π/3; বইয়ে শুধু 2nπ ± π/3।'),
  dict(qno='B6', label='(a)', kind='বইয়ের উত্তরে ছাপার ভুল', text='তৃতীয় সমাধানে π/6 বাদ পড়েছে; সঠিক (4n−1)π/6।'),
  dict(qno='B7', label='(b)', kind='বইয়ের উত্তর অসম্পূর্ণ', text='sin²x = 3/4 থেকে sin x = −√3/2 ও হয়। পূর্ণ উত্তর (2n+1)π/2, nπ ± π/3।'),
  dict(qno='B7', label='(i)', kind='প্রশ্নে ছাপার ভুল', text='প্রশ্নটি B৭(b) এর হুবহু একই ছাপা, আর বইয়ের উত্তর এর সাথে মেলে না। ছাপা অনুযায়ী সমাধান করা হয়েছে।'),
  dict(qno='B9', label='(a)', kind='বইয়ের উত্তর শর্তসাপেক্ষ', text='(4n+1)π/12 এর যেসব মানে tan2x অসংজ্ঞায়িত (n ≡ 2 mod 3), সেগুলো বাদ দিতে হবে।'),
  dict(qno='A12', label='(i)', kind='দুই বইয়েই একই ভুল', text='অসীম 7(A)·8(iv) এও একই প্রশ্ন, সেখানেও ±1/√3 ছাপা। দুই বইয়েই −1/√3 বাড়তি মূল।'),
  dict(id='ch7:os-o346a-6', qno='', label='', kind='অসীম বইয়ের উত্তর ভুল', text='অসীম 7(A)·8(i): বইয়ে x = 1, −5; কিন্তু x = −5 বসালে বাম পক্ষ tan⁻¹(1/2) − π হয়, তাই এটি বাড়তি মূল। সঠিক উত্তর শুধু x = 1।'),
  dict(id='ch7:os-o346a-3', qno='', label='', kind='অসীম বইয়ের উত্তর ভুল', text='অসীম 7(A)·7(xxi): বইয়ে θ = ±sin⁻¹(24/25); শুধু + মানটি শর্ত মানে, − মানে −3/4 হয়।'),
  dict(qno='B10', label='(b)', kind='অসীম বইয়ে ছাপার ভুল', text='অসীম 7(A)·7(x) এ একই প্রশ্নের উত্তর θ = ±π/4 + tan⁻¹√7 ছাপা; সঠিক রূপ π/4 ± tan⁻¹√7।'),
 ],
 'ch8': [
  dict(qno='C2', label='(c)', kind='বইয়ের উত্তরে ছাপার ভুল', text='বইয়ে "LD/7" ছাপা; হিসাব করলে সরণ LM/7।'),
  dict(qno='B6', label='(h)', kind='বইয়ের উত্তরে এককের ভুল', text='প্রশ্নে পাউন্ড-ওজন দেওয়া, বইয়ের উত্তরে কেজি-ওজন লেখা। সংখ্যা 12 ও 16 ঠিক আছে।'),
  dict(qno='A10', label='(l)', kind='অস্পষ্ট লেখা', text='আয়তক্ষেত্রের বাহুর দৈর্ঘ্য পাতার ভাঁজে ঢাকা। AB = 4, BC = 3 ধরলে বইয়ের উত্তর 14√2 N মেলে, তাই সেভাবে সমাধান করা হয়েছে।'),
 ],
}

def norm(q):
    return str(q or '').translate(BN).strip().rstrip('.')

def nboards(b):
    b = (b or '').strip()
    return len([x for x in re.split(r'[;,]', b) if x.strip()]) if b else 0

def qkey(p):
    m = re.match(r'([A-Za-z]*)(\d+)', p['qno'])
    return (m.group(1).upper(), int(m.group(2))) if m else ('~', 999)

def merge_oshim(probs, chid):
    files = sorted(glob.glob(OSHIM.get(chid, '/nonexistent')))
    for p in probs:
        p.setdefault('tags', ['কেতাব'])
    if not files:
        return probs
    byid = {p['id']: p for p in probs}
    for p in probs:
        p.setdefault('tags', ['কেতাব'])
    inserts = {}
    seen = set()
    for f in files:
        for it in json.load(open(f, encoding='utf-8'))['items']:
            it['board'] = re.sub("ম(?:\u09df|\u09af\u09bc)\\.'", "ম.'", it.get('board') or '')
            num = f"অসীম {it.get('os_ex','')}·{norm(it.get('os_no'))}{it.get('os_label','')}".replace(' ·', ' ')
            key = (it.get('os_ex'), norm(it.get('os_no')), it.get('os_label'))
            if key in seen:
                continue
            seen.add(key)
            mid = it.get('match_id') or ''
            if mid and mid in byid:
                k = byid[mid]
                k['tags'].append(num)
                segs = [s.strip() for s in (k.get('board') or '').split(';') if s.strip()]
                for s in [s.strip() for s in (it.get('board') or '').split(';') if s.strip()]:
                    if s not in segs:
                        segs.append(s)
                k['board'] = '; '.join(segs)
                continue
            after = it.get('after_id') or ''
            if after not in byid:
                after = probs[-1]['id']
            g = byid[after]
            np = dict(id=chid + ':os-' + it['id'], qno=g['qno'], label='অ', question=it['question'], board=it.get('board', ''),
                      book_answer=it.get('book_answer', ''), steps=it.get('steps', []), final_answer=it.get('final_answer', ''),
                      note=it.get('note', ''), incomplete=it.get('incomplete', False), tags=[num])
            inserts.setdefault(after, []).append(np)
    out = []
    for p in probs:
        out.append(p)
        out.extend(inserts.get(p['id'], []))
    return out

out = []
for ch in CHAPTERS:
    probs, seen = [], set()
    for f in sorted(glob.glob(f"/home/claude/{ch['dir']}/p[0-9]*[ab].json"), key=lambda s: (int(re.search(r'p(\d+)', s.split('/')[-1]).group(1)), s)):
        ps = json.load(open(f, encoding='utf-8'))['problems']
        if ch['trim_first'] and f.endswith(ch['trim_first']):
            ps = ps[next(i for i, p in enumerate(ps) if norm(p.get('qno')) == '1'):]
        for p in ps:
            p['qno'] = norm(p.get('qno'))
            k = (p['qno'], (p.get('label') or '').strip().lower(), re.sub(r'\s+', '', p['question'])[-60:])
            if k in seen and k[1]:
                continue
            seen.add(k)
            p['id'] = ch['id'] + ':' + p['id']
            p['star'] = nboards(p.get('board')) >= 2
            probs.append(p)
    if not probs:
        continue
    probs.sort(key=qkey)  # stable: keeps page order within a question
    probs = merge_oshim(probs, ch['id'])
    for p in probs:
        p['star'] = nboards(p.get('board')) >= 2
    out.append(dict(id=ch['id'], no=ch['no'], title=ch['title'], short=ch['short'], section=ch['section'], problems=probs, errors=ERRORS.get(ch['id'], [])))
    print(ch['id'], len(probs), 'parts', sum(p['star'] for p in probs), 'starred')

flat = [p for c in out for p in c['problems']]
json.dump(flat, open('/home/claude/kt/raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
subprocess.run(['node', '/home/claude/kt/prerender.js', '/home/claude/kt/raw.json', '/home/claude/kt/out.json', '/home/claude/kt/katex.css'], check=True)
rendered = {p['id']: p for p in json.load(open('/home/claude/kt/out.json', encoding='utf-8'))}
for c in out:
    c['problems'] = [rendered[p['id']] for p in c['problems']]
import os
os.makedirs('/home/claude/solution2/data', exist_ok=True)
meta = []
for c in out:
    byid = {p['id']: p for p in c['problems']}
    for e in c['errors']:
        if e.get('id') and e['id'] in byid:
            e['tagtext'] = ' · '.join(byid[e['id']].get('tags', []))
            e['gq'] = byid[e['id']]['qno']
    json.dump(c['problems'], open(f"/home/claude/solution2/data/{c['id']}.json", 'w', encoding='utf-8'), ensure_ascii=False)
    meta.append({k: c[k] for k in ('id', 'no', 'title', 'short', 'section', 'errors')} | {'count': len(c['problems']), 'stars': sum(p['star'] for p in c['problems'])})
import hashlib
build = hashlib.sha1(json.dumps(meta, ensure_ascii=False).encode() + b''.join(open(f'/home/claude/solution2/data/{c["id"]}.json','rb').read() for c in meta)).hexdigest()[:10]
data = json.dumps({'build': build, 'chapters': meta}, ensure_ascii=False).replace('</', '<\\/')
css = open('/home/claude/kt/katex.css', encoding='utf-8').read()
t = open('/home/claude/template4.html', encoding='utf-8').read().replace('__KATEXCSS__', css).replace('__DATA__', data)
open('/home/claude/solution2/index.html', 'w', encoding='utf-8').write(t)
