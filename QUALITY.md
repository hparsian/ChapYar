# سنجش پایداری چاپیار

## ۱٫۷۵ | ۲۰۲۶-۱۲-۲۹ | Chromium روی لینوکس

اشکال با اولویت بالا در ورود هم‌زمان به بایگانی. دو عملیات ممکن بود هر دو شناسه‌ای مشترک را تازه تشخیص دهند و درج دوم با خطای تکرار لغو شود. اکنون بررسی کلید و درج در همان تراکنش انجام می‌شوند. داده‌های قبلی بازنویسی نمی‌شوند.

| سنجه | روش و تعداد | ۱٫۷۴ | ۱٫۷۵ |
|---|---|---|---|
| عملیات شکست‌خورده | ۱۰ دور با دو گروه هم‌زمان و یک شناسهٔ مشترک در هر دور | ۱۰ از ۲۰ | ۰ از ۲۰ |
| رکورد جدید ذخیره‌نشده | ۳ شناسهٔ ساختگی در هر دور | ۱۰ از ۳۰ | ۰ از ۳۰ |
| خواندن همهٔ اسناد در مرحلهٔ درج | شمارش فراخوانی getAll در insertDocs، بدون بازنمایی نهایی | ۲۰ | ۰ |
| کادر | tests/quality.py با ۸۰ نمونهٔ ساختگی و ۸ نمونهٔ نامناسب برای برش | — | ۸۰ قبول و ۸ پرهیز صحیح |
| حفظ جوهر | tests/ink.py روی تصویر ساختگی | — | ۶۹۴ از ۶۹۴ پیکسل آزمون |

آزمون دائمی tests/archive.py یک دور ورود هم‌زمان شامل تکرار داخل گروه را نیز می‌سنجد. این نتایج دربارهٔ فایل‌های ذخیره‌نشده هنگام ورود هستند. حذف سند قبلی مشاهده نشد.

نرخ خرابی واقعی، سازگاری دستگاه‌ها، زمان شروع دوربین واقعی، دقت روی مجموعهٔ مستقل، پوشش کامل آفلاین، انطباق کامل دسترسی‌پذیری و نرخ بازیابی پس از قطع برق هنوز اندازه‌گیری نشده‌اند.

## 2026-12-29 — 76
21 web scripts passed. One synthetic two-page offline draft restored after reload, stale tab blocked, aborted write preserved previous revision, explicit deletion verified. Optional local storage only, not a backup. Extracted APK assets simulated in Chromium. Physical upgrade and crash rate unmeasured.

## 2026-12-29 — 77
Concurrent draft deletion during bitmap decoding (one synthetic two-page case) exposed stale pages on 76, zero on 77. Passed 21 web scripts and 4 extracted asset simulations. Physical upgrade and field crash rate unmeasured.

## 2026-12-29 — 78
Camera interruption, one synthetic stream with immediate capture call on unmute. Failed on 77, retained one page on 78 and resumed after fresh frame. 21 web scripts and 4 extracted asset simulations passed. Hardware recovery, physical upgrade and field crash rate unmeasured.

## 2026-12-29 — 79
One synthetic two-page receipt PDF in Chromium. Full-size source canvas allocations (1621 × 2300) fell from 4 to 2. Raw and processed RGBA matched version 78 on both pages. 21 web scripts and 5 extracted asset simulations passed. Device peak RAM, physical upgrade and field crash rate unmeasured.

## 2026-12-29 — 80
One two-page synthetic PDF cancelled before page two. Instrumented discarded canvases retained 7456600 pixels on 79 and zero on 80. Three previous pages preserved and retry passed. 21 web scripts and 5 extracted asset simulations passed. Device RAM, physical upgrade and field crash rate unmeasured.

## 2026-12-29 UTC — 81
One synthetic PDF with an unreferenced stream. Source reads in Chromium went from 8390585 bytes to 264121. Files may still require all bytes. Short read and stalled read cancellation preserved existing page. 21 web scripts and 5 extracted asset simulations passed. Device RAM, physical upgrade and field crash rate unmeasured.

## 2026-12-29 UTC — 82
Synthetic Chromium camera with edge detection off. At 480x640, frame-size camera canvas allocations dropped from two to one. At 3200x1800 the largest capture canvas was 2300x1294 and single capture stopped the stream. 22 web scripts and 5 extracted asset simulations passed. Device RAM, physical upgrade and field crash rate unmeasured.

## 2026-12-29 UTC — 83
12 synthetic low-light 640x800 images with the same geometry, differing contrast. Frames within 12 px of all four corners including proposals: 9/12 on 82, 12/12 on 83. Three additional frames require review. Uniform control rejected. 23 web scripts and 6 extracted asset simulations passed. Real-world accuracy, physical upgrade and crash rate unmeasured.

## 2026-12-29 UTC — 84
Automatic mode with shadow correction, three synthetic receipts with paper levels 150, 190 and 230. Sampled faint rule contrast rose from 47 to 55 on each, background held at 251 and blue/red outline channel differences exceeded 130. 24 web scripts and 7 extracted asset simulations passed. Physical print, device upgrade and field crash rate unmeasured.

## 2026-12-30 UTC — 85
Three synthetic shadow levels across automatic and white-paper modes in Chromium. Sampled contrast on an 8px rule increased from 1–6 to 29–41 with unchanged sampled background. Persian digit pixel contrast checked separately, not OCR. 25 web scripts and 8 extracted asset simulations passed. Physical print, device upgrade and field crash rate unmeasured.

## 2026-12-30 UTC — 86
White-paper filter, three synthetic neutral sheets with uneven illumination. Red/blue channel difference on six pale 2px strokes increased from 5–7 to 15–19 (input 13), gray and blank controls stayed neutral. 26 web scripts and 9 extracted asset simulations passed. Physical print, device upgrade and field crash rate unmeasured.

## 2026-12-30 UTC — 87
Chromium synthetic activation retained 3 obsolete shell caches before and 0 after. Previous, current, future, model and unrelated cache controls survived. Offline navigation passed. 26 web scripts and 9 extracted asset simulations passed. Device upgrade and field crash rate unmeasured.

## 2026-12-30 UTC — 88
Chromium synthetic synchronous quota exception during draft put produced 1 uncaught error before and 0 after. Both abort and quota tests retained live edits and restored the previous two-page snapshot. 26 web scripts and 9 extracted asset simulations passed. Offline worker tested on web only. Physical storage exhaustion, device upgrade and field crash rate unmeasured.

## 2026-12-30 UTC — 89
One synthetic empty draft falsely reported success and enabled autosave before. After validation it stayed stored across reload with autosave off and a failure notice. 27 web scripts and 10 extracted asset simulations passed. Device upgrade and field crash rate unmeasured.

## 2026-12-30 UTC — 90
One synthetic three-page draft with an unreadable middle PNG. Healthy pages recovered in order after consent increased from 0 to 2. Cancel opened none. Autosave stayed off and reload showed three stored pages. 28 web scripts and 11 extracted asset simulations passed. Device upgrade and field crash rate unmeasured.

## 2026-12-30 UTC — 91
One simulated 8001x8000 bitmap in a two-page draft. Oversized canvas allocation attempts dropped from 1 to 0, bitmap closed, both pages restored on retry without simulation. 29 web scripts and 12 extracted asset simulations passed. Actual peak RAM, device upgrade and field crash rate unmeasured.

## 2026-12-30 UTC — 92
One simulated 8001x8000 PNG header in a two-page draft. Bitmap decode attempts dropped from 1 to 0. Both pages restored on retry without simulation. 29 web scripts and 12 extracted asset simulations passed. Actual peak RAM, device upgrade and field crash rate unmeasured.

## 2026-12-30 UTC — 93
Two-page synthetic draft with capacity for one page. After failure the tracked temporary canvas area dropped from 70400 pixels to 0. Both pages restored on retry. 29 web scripts and 12 extracted asset simulations passed. Actual peak RAM, device upgrade and field crash rate unmeasured.

## 2026-12-30 UTC — 94
Two simulated stalled imports (image decode and small PDF read). Busy after cancellation at 1.5 s dropped from 2 to 0. Neither started the second file. Image URL revoked. 29 web scripts and 12 extracted asset simulations passed. Physical device upgrade and field crash rate unmeasured.

## 2026-12-30 UTC — 95
One stalled synthetic PDF range read stayed busy before. Afterward Chromium returned in 30046 ms with prior page intact (one real timer run). 29 web scripts and 12 extracted asset simulations passed. Physical device upgrade and field crash rate unmeasured.

## 2026-12-30 UTC — 96
One synthetic PDF cancelled at page two. Staged canvas area at teardown dropped from 2 x 3728300 pixels to zero. Three prior pages retained. 29 web scripts and 12 extracted asset simulations passed. Device RAM and upgrade unmeasured.

## 2026-12-30 UTC — 97
One simulated stalled PDF shutdown after stop on page two. Wait still pending at 4547 ms before, 69 ms web and 79 ms extracted assets after. Three prior pages retained. 29 web scripts and 12 extracted asset simulations passed. Physical device upgrade and field crash rate unmeasured.

## ۱٫۹۸ | ۲۰۲۶-۱۲-۳۰ | Chromium روی لینوکس

شدت بالا. دسترسی به تصویر رکورد خالی بازیابی کل سند را متوقف می‌کرد. اکنون پیش از رمزگشایی نوع داده بررسی می‌شود. بازیابی ناقص نیازمند تأیید است و ذخیره خودکار خاموش می‌ماند.

| روش و نمونه | ۱٫۹۷ | ۱٫۹۸ |
|---|---|---|
| یک پیش‌نویس سه‌صفحه‌ای با رکورد دوم خالی | صفر صفحه باز شد | هر دو صفحه سالم باز شدند |
| آزمون partial.py با یک سند شش‌صفحه‌ای و چهار خرابی | هنوز اندازه‌گیری نشده | دو صفحه سالم با تأیید، صفر با انصراف، شمارش اولیه پس از بازخوانی ۶ |
| آزمون‌های وب و شبیه‌سازی منابع اندروید | ۲۹ و ۱۲ موفق | ۲۹ و ۱۲ موفق |
| نصب ارتقایی روی گوشی و نرخ خرابی واقعی | هنوز اندازه‌گیری نشده | هنوز اندازه‌گیری نشده |

## ۱٫۹۹ | ۲۰۲۶-۱۲-۳۰ | Chromium روی لینوکس

خطر فشار حافظه در بازیابی چند ویرایش خراب. بوم تصویر اصلی صفحهٔ ردشده تا پایان عملیات خارج از محاسبهٔ ظرفیت باقی می‌ماند. اکنون همان لحظه آزاد می‌شود.

| روش و نمونه | ۱٫۹۸ | ۱٫۹۹ |
|---|---|---|
| مساحت یک بوم موقت ۲۲۰ در ۳۲۰ هنگام شروع صفحه بعد در partial.py | ۷۰۴۰۰ پیکسل | صفر در وب و شبیه‌سازی منابع APK |
| بازیابی یک سند هفت‌صفحه‌ای با پنج خرابی | هنوز اندازه‌گیری نشده | دو صفحه سالم، شمارش اولیه بعد از بازخوانی ۷ |
| آزمون‌های وب و اندروید | ۲۹ و ۱۲ موفق | ۲۹ و ۱۲ موفق |
| اوج حافظه و ارتقا روی گوشی واقعی | هنوز اندازه‌گیری نشده | هنوز اندازه‌گیری نشده |

## ۱٫۱۰۰ | ۲۰۲۶-۱۲-۳۰ | Chromium روی لینوکس

شدت متوسط. قطع دوربین پیش از ثبت شنوندهٔ قطع، رابط را تا پایان مهلت راه‌اندازی معطل می‌کرد. وضعیت جریان هنگام تحویل هم بررسی می‌شود.

| روش و نمونه | ۱٫۹۹ | ۱٫۱۰۰ |
|---|---|---|
| یک جریان متوقف‌شده در camera.py، مهلت ۱۵۰۰ میلی‌ثانیه | اتصال دوباره پنهان ماند | دکمه ظاهر شد و یک صفحه قبلی حفظ شد |
| آزمون‌های وب و اندروید | ۲۹ و ۱۲ موفق | ۲۹ و ۱۲ موفق |
| قطع دوربین و نصب ارتقایی روی گوشی واقعی | هنوز اندازه‌گیری نشده | هنوز اندازه‌گیری نشده |

## ۱٫۱۰۱ | ۲۰۲۶-۱۲-۳۰ | Chromium روی لینوکس

شدت بالا. خطای خواندن فریم حلقهٔ پیش‌نمایش را متوقف می‌کرد. اکنون برنامه جریان دوربین را می‌بندد و امکان اتصال دوباره می‌دهد.

| روش و نمونه | ۱٫۱۰۰ | ۱٫۱۰۱ |
|---|---|---|
| یک خطای ساختگی drawImage پس از ثبت یک صفحه در camera.py | دکمه اتصال پس از دو ثانیه پنهان بود | دکمه در مهلت دو ثانیه ظاهر شد، جریان قبلی بسته شد و صفحه پس از اتصال باقی ماند |
| آزمون‌های وب و اندروید | ۲۹ و ۱۲ موفق | ۲۹ و ۱۲ موفق |
| تماس تلفنی و نصب ارتقایی روی گوشی واقعی | هنوز اندازه‌گیری نشده | هنوز اندازه‌گیری نشده |

## ۱٫۱۰۲ | ۲۰۲۶-۱۲-۳۰ | Chromium روی لینوکس

شدت متوسط. نوشتن مجدد عرض و ارتفاع ثابت، بوم پیش‌نمایش را در هر فریم بازنشانی می‌کرد. اکنون فقط اندازهٔ تغییرکرده تنظیم می‌شود.

| روش و نمونه | ۱٫۱۰۱ | ۱٫۱۰۲ |
|---|---|---|
| شمارش تغییر صفات ابعاد با MutationObserver در سه فریم ثابت از جریان ۴۸۰ در ۶۴۰ در camera.py | ۶ | صفر در وب و شبیه‌سازی منابع APK |
| آزمون‌های وب و اندروید | ۲۹ و ۱۲ موفق | ۲۹ و ۱۲ موفق |
| مصرف حافظه، باتری و نصب ارتقایی روی گوشی | هنوز اندازه‌گیری نشده | هنوز اندازه‌گیری نشده |

## ۲۰۲۶-۱۲-۳۰ | آزمون لبهٔ روشن در Chromium لینوکس

آزمون tests/light_edges.py شامل سه هندسه در هشت سطح اختلاف خاکستری، متن فارسی ساختگی و تصویر ۶۴۰ در ۴۸۰ است. معیار این آزمون حداکثر خطای ۱۲ پیکسل برای هر گوشه، معادل ۱٫۵٪ قطر تصویر است. سه کنترل بدون مرز تصویر یکسان دارند. منابع APK در مرورگر اجرا شدند.

| نمونه در هر اجرا | منابع ۱٫۱۰۱ | منابع ۱٫۱۰۲ | وب ۱۰۲ |
|---|---|---|---|
| اختلاف ۴ تا ۲۴ از ۲۵۵ | ۱۸ از ۱۸ | ۱۸ از ۱۸ | ۱۸ از ۱۸ |
| اختلاف ۲ | ۰ از ۳ | ۰ از ۳ | ۰ از ۳ |
| اختلاف صفر، برش کاذب | ۰ از ۳ | ۰ از ۳ | ۰ از ۳ |
| بیشترین خطای کادر تشخیص داده شده | ۱۰٫۵۳ پیکسل | ۱۰٫۵۳ پیکسل | ۱۰٫۵۳ پیکسل |
| بیشترین زمان فراخوانی تشخیص در ۲۴ اجرا | ۱۴۵٫۶ ms | ۱۰۸ ms | ۱۰۹ ms |

محدودیت با شدت متوسط در مرز بسیار کم‌رنگ تکرار شد. پیش از تغییر آستانه، پیشنهاد دستی را با نویز و نور نامتوازن بسنجید. زمان‌ها مربوط به یک اجرا هستند. دقت روی مجموعهٔ مرجع واقعی هنوز اندازه‌گیری نشده است.

## ۱٫۱۰۳ | ۲۰۲۶-۱۲-۳۰ | Chromium روی لینوکس

شدت متوسط. آستانهٔ قبلی اختلاف دو درجه را کنار می‌گذاشت. روی زمینهٔ روشن یکنواخت با کنترل حاشیه و پیوستگی ضلع‌ها، فقط پیشنهاد دستی فعال می‌شود.

| آزمون light_edges.py در ۶۴۰ در ۴۸۰ | ۱٫۱۰۲ | ۱٫۱۰۳ وب و منابع APK |
|---|---|---|
| اختلاف ۲، پیشنهاد با خطای حداکثر ۱۲ پیکسل | ۰ از ۳ | ۳ از ۳، بیشینه ۹٫۰۷ پیکسل، بدون برش خودکار |
| اختلاف ۴ تا ۲۴، خودکار | ۱۸ از ۱۸ | ۱۸ از ۱۸ |
| اختلاف ۲، نویز مثبت و منفی ۲ و افت نور ۱۶ | هنوز اندازه‌گیری نشده | ۰ از ۳ |
| کنترل بدون مرز با و بدون نویز، کادر کاذب | هنوز اندازه‌گیری نشده برای ترکیب | ۰ از ۶ |
| آزمون روی گوشی واقعی | هنوز اندازه‌گیری نشده | هنوز اندازه‌گیری نشده |

## ۱٫۱۰۴ | ۲۰۲۶-۱۲-۳۰ | Chromium روی لینوکس

شدت متوسط. تغییر نور حاشیه تشخیص سطح کاغذ را مختل می‌کرد. تخمین نور از چهار گوشه و میانگین محلی روی تصویر کوچک فقط برای پیشنهاد دستی استفاده می‌شود.

| آزمون light_edges.py در ۶۴۰ در ۴۸۰ با حداکثر خطای ۱۲ پیکسل | ۱٫۱۰۳ | ۱٫۱۰۴ وب و منابع APK |
|---|---|---|
| اختلاف ۲، نویز ±۲، افت نور ۱۶ یا ترکیب، سه هندسه در هر حالت | ۰ از ۹ | ۹ از ۹ پیشنهادی، بیشینه ۱۱٫۶۹ پیکسل |
| کنترل بدون مرز، چهار حالت، سه تکرار | ۰ کادر کاذب از ۱۲ | ۰ از ۱۲ |
| اختلاف ۴ تا ۲۴، خودکار | ۱۸ از ۱۸ | ۱۸ از ۱۸ |
| دقت دوربین و نصب ارتقایی روی گوشی | هنوز اندازه‌گیری نشده | هنوز اندازه‌گیری نشده |

## ۱٫۱۰۵ | ۲۰۲۶-۱۲-۳۰ | Chromium روی لینوکس

شدت متوسط. در پس‌زمینهٔ شطرنجی مرز اولیه دقیق نبود. مرز ناحیهٔ روشن فقط برای اصلاح پیشنهاد نزدیک به کادر اولیه بررسی می‌شود.

| آزمون light_edges.py در ۶۴۰ در ۴۸۰ با حداکثر خطای ۱۲ پیکسل | ۱٫۱۰۴ | ۱٫۱۰۵ وب و منابع APK |
|---|---|---|
| پیشنهاد روی شطرنجی، سه هندسه، بیشینه خطای گوشه | ۲ از ۳، ۱۹٫۸۹ پیکسل | ۳ از ۳، ۱۰٫۴۳ پیکسل |
| سایهٔ شعاعی روی مرز با اختلاف ۲ | ۲ از ۳ | ۲ از ۳، ضلع پوشیده فقط ۱۰ نمونهٔ معتبر از ۲۴ داشت |
| سایهٔ شعاعی با اختلاف ۱۴۰ | ۳ از ۳ خودکار | ۳ از ۳ خودکار |
| آزمون گوشی و ارتقا | هنوز اندازه‌گیری نشده | هنوز اندازه‌گیری نشده |

## ۱٫۱۰۶ | ۲۰۲۶-۱۲-۳۰ | Chromium روی لینوکس

شدت متوسط. سایه روی یک ضلع کم‌رنگ مانع پیشنهاد کادر می‌شد. با بررسی دو انتهای ضلع و تاریکی دو طرف فقط پیشنهاد دستی مجاز است.

| آزمون light_edges.py در ۶۴۰ در ۴۸۰ با حداکثر خطای ۱۲ پیکسل | ۱٫۱۰۵ | ۱٫۱۰۶ وب و منابع APK |
|---|---|---|
| سایهٔ شعاعی روی مرز با اختلاف ۲ | ۲ از ۳ | ۳ از ۳ |
| سایهٔ شعاعی با اختلاف ۱۴۰ | ۳ از ۳ خودکار | ۳ از ۳ خودکار |
| سایه بدون مرز کاغذ | صفر پیشنهاد از ۳ | صفر پیشنهاد از ۳ |
| آزمون گوشی و ارتقا | هنوز اندازه‌گیری نشده | هنوز اندازه‌گیری نشده |

## ۱٫۱۰۶ | ۲۰۲۶-۱۲-۳۱ | بازیابی آفلاین در Chromium لینوکس

| روش آزمون در tests/draft.py | تعداد اجرا | نتیجه |
|---|---|---|
| بستن تب هنگام رمزگذاری تصویر سوم و بارگذاری مجدد تب اول | ۳ | در هر سه اجرا دو صفحهٔ ذخیره‌شده، چرخش، روشنایی و پیکسل نمونهٔ صفحهٔ اول بازیابی شدند |
| قطع برق یا توقف فرایند روی گوشی واقعی | ۰ | هنوز اندازه‌گیری نشده |

صفحهٔ سوم و تغییر روشنایی که هنوز ذخیره نشده بودند در نسخهٔ بازیابی‌شده وجود نداشتند.

## ۱٫۱۰۶ | ۲۰۲۶-۱۲-۳۱ | ذخیره هنگام رفتن به پس‌زمینه

| روش آزمون draft_background.py در Chromium لینوکس | نمونه | نتیجه |
|---|---|---|
| توقف زمان‌سنج ۵۰۰ میلی‌ثانیه‌ای و شبیه‌سازی visibilitychange پس از تغییر روشنایی از ۸ به ۱۹ | وب و منابع استخراج‌شدهٔ APK، هر کدام یک بار | هر دو پس از تأیید ذخیره و بارگذاری مجدد، دو صفحه، چرخش و روشنایی ۱۹ را بازیابی کردند |
| توقف فرایند پیش از تأیید ذخیره روی گوشی | ۰ | هنوز اندازه‌گیری نشده |

در آزمایش کنترل وب با زمان‌سنج متوقف و بدون رویداد، پیام ذخیرهٔ مجدد طی ۳ ثانیه ظاهر نشد.

## ۱٫۱۰۶ | ۲۰۲۶-۱۲-۳۱ | توقف فرایند نمایش Chromium در لینوکس

در draft_background.py پس از تأیید ذخیره، تبدیل تصویر سوم به PNG را معلق کردیم و فرایند نمایش تب آزمایشی را متوقف کردیم. پس از دریافت رویداد crash، بازیابی در تبی تازه انجام شد.

| محیط | تعداد اجرا | بازیابی دو صفحه، چرخش، روشنایی ۱۹ و پیکسل آبی نمونه |
|---|---|---|
| وب | ۲ | ۲ موفق |
| منابع APK در Chromium | ۲ | ۲ موفق |
| توقف کل برنامه روی اندروید واقعی | ۰ | هنوز اندازه‌گیری نشده |

صفحهٔ سوم و روشنایی ۳۳ هنوز ذخیره نشده بودند و بازیابی نشدند. فرایند اصلی مرورگر در طول آزمون فعال ماند.

## ۱٫۱۰۶ | ۲۰۲۶-۱۲-۳۱ | راه‌اندازی مجدد Chromium لینوکس

در draft_restart.py پس از تأیید ذخیرهٔ دو صفحه، هنگام تبدیل تصویر سوم، فرایند اصلی مرورگر آزمایشی با SIGKILL متوقف شد. مرورگر تازه همان پروفایل موقت را باز کرد.

| محیط | اجراهای نهایی | بازیابی ترتیب دو صفحه، رنگ نمونه از هر صفحه و روشنایی ۱۲ |
|---|---|---|
| وب | ۲ | ۲ موفق |
| منابع استخراج‌شده از APK در Chromium | ۲ | ۲ موفق |
| توقف برنامه روی گوشی واقعی | ۰ | هنوز اندازه‌گیری نشده |

روشنایی ۲۵ و صفحهٔ سوم هنوز ذخیره نشده بودند و برنگشتند. این آزمون قطع برق را شبیه‌سازی نمی‌کند.

## اندروید ۱٫۱۰۷ | ۲۰۲۶-۱۲-۳۱

نسخهٔ ۱۰۶ فیلتر دریافت اشتراک نداشت. در مانیفست APK جدید SEND و SEND_MULTIPLE برای عکس و PDF ثبت شدند. آزمون test_incoming.py روی منابع APK در Chromium، انصراف و افزودن دو عکس و یک PDF به سند باز را تأیید کرد. نمایش در فهرست اشتراک اندروید، تحویل مجوز URI و نصب ارتقایی روی گوشی واقعی هنوز آزموده نشده‌اند.

## اندروید ۱٫۱۰۸ | ۲۰۲۶-۱۲-۳۱

شدت متوسط. در ۱٫۱۰۷ پس از تأیید افزودن و دریافت فهرست خالی، پنجره بدون توضیح بسته شد. در آزمون test_incoming.py روی منابع APK در Chromium، فهرست خالی و لغو تحویل هر دو پیام راهنما دادند. انصراف کاربر پیش از افزودن خطایی نشان نداد. در یک آزمون لغو، چهار صفحه و هویت صفحهٔ اول حفظ شد. انتقال واقعی URI و ارتقا روی گوشی هنوز اندازه‌گیری نشده‌اند.

## ۲۰۲۶-۱۲-۳۱ | دریافت گروهی فایل خراب در Chromium لینوکس

آزمون android/test_incoming.py با شبیه‌سازی تحویل فایل به منابع APK و چهار صفحهٔ موجود اجرا شد. در هر دستهٔ سه‌تایی فایل دوم خراب بود. برای مقایسهٔ ۱٫۱۰۷ بخش‌های مخصوص لغو در ۱٫۱۰۸ کنار گذاشته شدند.

| نسخه | دستهٔ PNG و دستهٔ PDF | درخواست مجدد |
|---|---|---|
| ۱٫۱۰۷ | ۴ فایل سالم اضافه و ۲ خطا اعلام شد | ۱ موفق |
| ۱٫۱۰۸ | ۴ فایل سالم اضافه و ۲ خطا اعلام شد | ۱ موفق |

در هر دو اجرا ترتیب و هویت چهار صفحهٔ اولیه حفظ شد. دریافت واقعی از پیام‌رسان روی گوشی هنوز اندازه‌گیری نشده است.

## ۱٫۱۰۹ | ۲۰۲۶-۱۲-۳۱ | Chromium لینوکس

شدت متوسط. در منابع اندروید ۱٫۱۰۸ فایل «فاکتور ۹» با نوع عمومی به مسیر تصویر رفت و وارد نشد. در ۱٫۱۰۹ برای فایل با نوع عمومی یا خالی و بدون پسوند PDF، پنج بایت آغازین بررسی می‌شود. این تشخیص پس از تحویل فایل است و فیلتر منوی اندروید تغییری نکرد.

| آزمون | نتیجه |
|---|---|
| test_incoming.py روی منابع APK، سه PDF و یک PNG بدون پسوند | ۴ از ۴ وارد شد |
| imports.py وب، یک PDF بدون پسوند و نوع | یک بار بررسی بازهٔ ۰ تا ۵ و ورود موفق |
| اشتراک واقعی و نصب ارتقایی روی گوشی | هنوز اندازه‌گیری نشده |

## اندروید ۱٫۱۱۰ | ۲۰۲۶-۱۲-۳۱

شدت متوسط. در ۱٫۱۰۹ نوع application/octet-stream در فیلتر اشتراک و شرط پذیرش غایب بود. در ۱٫۱۱۰ برای SEND و SEND_MULTIPLE ثبت شد. مجوز خواندن هر URI همچنان بررسی می‌شود.

| آزمون | نتیجه |
|---|---|
| test_share_filter.py و بررسی مانیفست APK | نوع عمومی ثبت شد، بدون فیلتر فراگیر |
| ShareTypeTest روی JVM | ۶ پذیرش و ۶ رد مطابق انتظار |
| test_incoming.py در Chromium با یک فایل ناشناخته و یک عکس سالم با نوع عمومی | خطای فایل اول، ورود عکس و حفظ ۴ صفحه |
| منوی گوشی، مجوز واقعی و نصب ارتقایی | هنوز اندازه‌گیری نشده |

## ۲۰۲۶-۱۲-۳۱ | بازیابی عکس‌های اشتراکی هم‌نام

در android/test_incoming.py سه تصویر ساختگی قرمز، آبی و سبز با نام یکسان «رسید ۱۲.png» به منابع APK در Chromium لینوکس تحویل داده شد. نام و رنگ پیکسل (۳۰، ۴۰) هر صفحه به ترتیب، پیش و پس از بارگذاری مجدد و بازیابی پیش‌نویس مقایسه شد.

| نسخه | ورود | بازیابی با ترتیب درست |
|---|---|---|
| ۱٫۱۰۹ | ۳ از ۳ | ۳ از ۳ |
| ۱٫۱۱۰ | ۳ از ۳ | ۳ از ۳ |

تحویل از طریق منوی واقعی اندروید هنوز اندازه‌گیری نشده است.

## ۱٫۱۱۱ | ۲۰۲۶-۱۲-۳۱ | ورود گروهی در Chromium لینوکس

شدت متوسط. کنترل ظرفیت تصویر پس از بازکردن آن انجام می‌شد. اکنون اگر حتی یک پیکسل ظرفیت نمانده باشد، پیش از خواندن فایل بعدی ورود متوقف و تعداد فایل‌های باقی‌مانده اعلام می‌شود.

| tests/import_capacity.py با ۱۵ تصویر و سقف شبیه‌سازی‌شدهٔ ۸۰ هزار پیکسل | دفعات decode | صفحات پذیرفته‌شده |
|---|---|---|
| وب ۱۰۹ و منابع APK ۱٫۱۱۰، هر کدام یک اجرا | هر کدام ۱۵ | اول و سوم |
| وب ۱۱۱ و منابع APK ۱٫۱۱۱، هر کدام یک اجرا | هر کدام ۳ | اول و سوم |

مصرف حافظه و ارتقا روی گوشی واقعی هنوز اندازه‌گیری نشده است.

## ۱٫۱۱۲ | ۲۰۲۶-۱۲-۳۱ | کنترل ظرفیت PNG در Chromium لینوکس

شدت متوسط. نسخهٔ ۱٫۱۱۱ پیش از کنترل ظرفیت تصویر ۳۰۰۰×۳۰۰۰ را باز می‌کرد. اکنون برای PNG شناخته‌شده، اندازهٔ نهایی از ۲۴ بایت نخست محاسبه و پس از باز شدن دوباره بررسی می‌شود.

| tests/import_capacity.py با سقف شبیه‌سازی‌شده | نتیجه |
|---|---|
| ۱۵ فایل و ظرفیت ۸۰ هزار پیکسل | وب قبلی ۳ بار decode، وب جدید و منابع APK جدید هر کدام ۲ بار، همان صفحات اول و سوم |
| یک تصویر ۴۶۰۰×۴۰۰ و ظرفیت ۴۶۰ هزار پیکسل | ورود موفق در اندازهٔ ۲۳۰۰×۲۰۰ در وب و منابع APK |

مصرف حافظه و ارتقا روی گوشی واقعی هنوز اندازه‌گیری نشده است.

### ۱٫۱۱۳ — ۲۰۲۶-۱۲-۳۱

| آزمون Chromium با ظرفیت ساختگی ۸۰ هزار پیکسل | نتیجه |
|---|---|
| ۱۵ فایل JPEG در tests/import_capacity.py | در ۱۱۲ سه بار و در ۱۱۳ دو بار decode، با حفظ صفحات اول و سوم در وب و منابع APK |
| ۱۵ فایل PNG | دو بار decode و حفظ همان ترتیب |
| چهار ورودی سرآیند JPEG | تشخیص ابعاد نمونهٔ progressive و بازگشت به مسیر عادی برای سه نمونهٔ نامعتبر یا ناقص |

شدت متوسط. پیش از این ظرفیت JPEG پس از بازکردن عکس بررسی می‌شد. اکنون تا ۶۴ کیبی‌بایت از ابتدای فایل بررسی می‌شود و کنترل نهایی باقی است. مصرف حافظه، منوی اشتراک‌گذاری و ارتقا روی گوشی واقعی هنوز اندازه‌گیری نشده است.

### بررسی اشتراک‌گذاری ۱٫۱۱۳ — ۲۰۲۶-۱۲-۳۱

آزمون ابزار تشخیص با ۵ سناریوی ساختگی (پاسخ کامل، نبود مقصد PDF گروهی و سه پاسخ نامعتبر) موفق بود.
آزمون فیلتر مانیفست، ShareType و دریافت شبیه‌سازی‌شده در منابع APK موفق بودند.
ثبت مقصد در مدیر بسته‌های گوشی و نمایش واقعی در منو هنوز اندازه‌گیری نشده است.

### حریم خصوصی ورود فایل ۱٫۱۱۳ — ۲۰۲۷-۰۱-۰۱

در tests/import_privacy.py با Chromium و نمای ۳۹۰×۸۴۴ یک PNG و یک PDF ساختگی در هر یک از دو حالت آنلاین و آفلاین وارد شدند. هیچ درخواست غیر GET یا نشانی حاوی نام آزمایشی مشاهده نشد. سرور محلی درخواست کنترل مثبت را تشخیص داد.
در آزمایش مجزا، یک POST ساختگی multipart به مسیر receive با وجود فعال بودن سرویس‌ورکر به سرور محلی رسید. این مسیر در محصول فعال نیست. افزودن share_target به‌تنهایی حریم خصوصی را تضمین نمی‌کند. نمایش منو روی گوشی هنوز اندازه‌گیری نشده است.

### اشتراک‌گذاری و قطع ارتباط — ۲۰۲۷-۰۱-۰۱، نسخه ۱٫۱۱۳

در Chromium با منابع APK و رابط شبیه‌سازی‌شده، دو PNG و یک PDF در دو نوبت آفلاین به یک صفحهٔ قبلی افزوده شدند. صفحهٔ اول حفظ شد و درخواست HTTP غیر GET، خارج از میزبان محلی یا با نشان نام آزمایشی مشاهده نشد.
در کنترل مثبت وب، یک درخواست multipart از صفحه‌ای بدون سرویس‌ورکر به سرور محلی رسید. این آزمایش رفتار fetch را می‌سنجد و آزمون منوی واقعی گوشی نیست.

### اندروید ۱٫۱۱۴ — ۲۰۲۷-۰۱-۰۱

شدت متوسط. اگر هنگام تحویل فایل انتخابگر، پردازش دیگری یا دوربین فعال باشد، load بدون ورود فایل برمی‌گردد. در یک نمونهٔ تأخیر شبیه‌سازی‌شده با busy در test_incoming.py، نسخهٔ ۱۱۳ بی‌پیام بود و ۱۱۴ پیام اشتراک‌گذاری مجدد نشان داد و صفحهٔ قبلی حفظ شد.
۱۰ اجرای موفق شامل چهار آزمون وب، چهار آزمون روی منابع APK و دو آزمون فیلتر و ابزار تشخیص بود. نمایش منو و ارتقا روی گوشی واقعی هنوز اندازه‌گیری نشده است.

### اندروید ۱٫۱۱۵ — ۲۰۲۷-۰۱-۰۱

شدت متوسط. در نسخه ۱۱۴، هنگام تحویل دیرهنگام فایل به ویرایشگر مشغول، انتخابگر بسته می‌شد و ارسال مجدد لازم بود. در ۱۱۵ یک دسته در حافظه تا تصمیم کاربر باقی می‌ماند. صف با بستن برنامه پایدار نیست.
در دو سناریوی ساختگی test_incoming.py لغو، صفحه قبلی را حفظ کرد و تأیید، یک صفحه افزود و درخواست بعدی را نگه داشت. چهار آزمون منابع APK، چهار آزمون وب و دو آزمون فیلتر و تشخیص موفق بودند. ارتقا و منوی گوشی واقعی هنوز اندازه‌گیری نشده است.

### Android 1.116 — 2027-01-01 UTC
شدت بالا برای کاربر درگیر. در شبیه‌سازی نبود Blob.arrayBuffer و سقف پیام ۳۲ کیبی‌بایت، انتقال عکس در ۱۱۵ شکست خورد. در ۱۱۶ با FileReader و قطعات کوچک، یک نمونهٔ ساختگی ۲۰۰۰۰۳ بایتی با نوع PNG در test_transfer.py بایت‌به‌بایت تطبیق داشت. ۱۰ مجموعه موفق، صفر شکست. علت روی گوشی گزارش‌دهنده، زمان ذخیره و نرخ موفقیت دستگاه‌ها هنوز اندازه‌گیری نشده است.

### Android 1.117 / Web 114 — 2027-01-01 UTC
شدت متوسط. در شبیه‌سازی لغو ذخیره تصویر در ۱۱۶، پیام دانلود باقی ماند چون نتیجه اندروید بررسی نمی‌شد. در test_transfer.py با بوم ساختگی و لمس دوباره، پیام لغو و موفقیت در هر دو حالت مطابق پاسخ بود. ۱۰ مجموعه موفق، صفر شکست در اجرای نهایی. سرعت و حفظ اطلاعات روی گوشی واقعی هنوز اندازه‌گیری نشده است.

### Android 1.118 — 2027-01-01 UTC
شدت بالا. بی‌پاسخ ماندن FileReader در ۱۱۷ انتقال را مسدود کرد. در test_transfer.py با زمان‌سنج شتاب‌یافته، مهلت ۳۰ ثانیه‌ای خواندن هر قطعه و سپس شکست نوشتن در قطعه ۱۷۱ شبیه‌سازی شد. هر دو بار انتقال لغو شد و در تلاش سوم ۸۳۸۸۶۱۱ بایت دریافت شد. ۱۰ مجموعه موفق، صفر شکست نهایی. سرعت و رفتار در کمبود فضای گوشی واقعی هنوز اندازه‌گیری نشده است.

### 2027-01-01 UTC — Web 114 / Android 1.118
| شاخص | روش و نمونه | نتیجه |
|---|---|---|
| حفظ آخرین پیش‌نویس کامل | tests/draft_restart.py، توقف اجباری Chromium هنگام رمزگذاری صفحه سوم، یک بار وب و یک بار منابع APK | ۴ از ۴ صفحهٔ ذخیره‌شده با ترتیب، ابعاد و هش کل پیکسل‌های RGBA یکسان بازیابی شد. روشنایی صفحه اول نیز در هر دو اجرا مطابق آخرین ذخیره بود. |
| بازیابی پس از بسته شدن روی گوشی واقعی | صفر دستگاه | هنوز اندازه‌گیری نشده |

۴ مجموعه وب و ۳ مجموعه منابع APK موفق بودند. اجرای اضافی draft.py روی منابع APK به علت وابستگی به Service Worker وب متوقف شد. تغییرات ناتمام پس از آخرین ذخیره در معیار حفظ اطلاعات لحاظ نشده‌اند.

### 2027-01-01 UTC — Web 114 / Android 1.118
| شاخص | روش و نمونه | نتیجه |
|---|---|---|
| بازیابی پس از اتمام سهمیه | draft_restart.py در Chromium با سهمیه ۱۰۲۴ بایت، یک بار وب و یک بار منابع APK | دو تراکنش با QuotaExceededError متوقف شدند. هر سه صفحه تا پیش از توقف اجباری در ویرایشگر ماندند. پس از راه‌اندازی مجدد، ۴ از ۴ صفحهٔ قبلاً ذخیره‌شده با تطبیق ابعاد، ترتیب و هش تمام پیکسل‌ها بازیابی شد. صفحه سوم و ویرایش جدید ذخیره نشدند. |
| پرشدن فضای فیزیکی گوشی | صفر دستگاه | هنوز اندازه‌گیری نشده |

سه مجموعه restart، background و capacity در هر دو محیط موفق شدند.

### 2027-01-01 UTC — Web 115 / Android 1.119
شدت بالا. پس از اتمام سهمیه با وجود پیش‌نویس قبلی، فعال‌سازی مجدد قفل بود. تلاش مجدد با انتخاب کاربر از همان تراکنش و بررسی نسخه استفاده می‌کند.
| شاخص | روش و نمونه | نتیجه |
|---|---|---|
| بازیابی پس از تلاش مجدد | draft_restart.py در Chromium، وب و منابع APK، افزایش سهمیه پس از خطا و توقف اجباری پس از تأیید ذخیره | ۶ از ۶ صفحه با ابعاد، ترتیب و هش کامل پیکسل‌های اولیه و روشنایی ویرایش‌شده صفحه اول بازیابی شدند |
| ارتقای واقعی گوشی و سرعت ذخیره | صفر دستگاه | هنوز اندازه‌گیری نشده |

۷ اجرای وب و ۴ اجرای منابع APK موفق شدند.

### 2027-01-01 UTC — Web 115 / Android 1.119
| شاخص | روش و نمونه | نتیجه |
|---|---|---|
| بازیابی پس از محدودیت ظرفیت | draft_capacity.py در Chromium، یک سند ساختگی ۲۴ صفحه‌ای در وب و منابع APK، سقف شبیه‌سازی‌شده ۲۳ صفحه | در هر ۶ تلاش ناموفق ابعاد حداقل ۴۶ بوم موقت به صفر رسید و میز کار خالی ماند. پس از رفع محدودیت بدون بازخوانی، در هر دو اجرا نام، ترتیب و PNG اصل هر ۲۴ صفحه برابر بود. |
| مصرف واقعی RAM گوشی | صفر دستگاه | هنوز اندازه‌گیری نشده |

۵ اجرای آزمون موفق، صفر شکست. صفرشدن ابعاد بوم معادل اندازه‌گیری حافظه آزادشده نیست.

### 2027-01-01 UTC — Web 115 / Android 1.119
آزمون tests/pdf_batch.py در Chromium، ۲۴ فاکتور ساختگی ۷۲۰×۹۶۰، یک اجرا برای هر حالت. زمان فقط ساخت PDF و حافظه اختلاف usedSize موتور JS پیش و پس از ساخت است.
| تصاویر در برگه | برگه | زمان وب / منابع APK (میلی‌ثانیه) | اختلاف حافظه هر اجرا (بایت) | حجم فایل (بایت) |
|---|---|---|---|---|
| ۱ | ۲۴ | 95.2 / 94.6 | 91008 | 426682 |
| ۴ | ۶ | 110.9 / 106.7 | 50048 | 422283 |

در ۴ فایل، ۹۶ تصویر با JPEG مرجع مرورگر بایت‌به‌بایت برابر بودند. موقعیت در محدوده برگه و رنگ نقطه نمونه پس از رندر با PyMuPDF بررسی شد. اوج RAM گوشی و خوانایی اعداد روی اسناد واقعی هنوز اندازه‌گیری نشده است.

### 2027-01-01 UTC — Web 115 / Android 1.119
tests/pdf_batch.py --stress در Chromium با تنظیم ۶۴ مگابایت برای old space موتور V8، دو نوار پُرجزئیات ساختگی روی هر یک از ۲۴ تصویر ۷۲۰×۹۶۰. هر ترکیب یک بار، زمان فقط ساخت PDF.
| تصویر در برگه | حجم بایت | زمان وب / منابع APK به میلی‌ثانیه | تغییر usedSize وب / منابع APK به بایت |
|---|---|---|---|
| ۱ | 10038016 | 306.7 / 251.2 | 90908 / 131300 |
| ۴ | 10033617 | 230.7 / 244.9 | 29024 / 29024 |

نمونه تک‌نواری به حداقل ۸ میلیون بایت نرسید. پس از تقویت ورودی، چهار اجرای عادی و فشار مجموعاً هشت فایل ساختند. ۹۶ تصویر آزمون فشار و ۹۶ تصویر عادی با JPEG مرجع برابر بودند. اختلاف حافظه جاوااسکریپت شامل کل حافظه تصاویر نیست. اوج RAM گوشی هنوز اندازه‌گیری نشده است.
