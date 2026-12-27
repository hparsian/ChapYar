# چاپیار

[اجرای چاپیار و نصب روی گوشی یا کامپیوتر](https://hparsian.github.io/ChapYar/)

اسکن با دوربین، اصلاح کادر و نور، مرتب‌سازی صفحات، خروجی PDF و چاپ. عکس‌ها و اسناد در مرورگر پردازش می‌شوند. پیش از بستن برنامه، خروجی را ذخیره کنید.

- اندروید — در Chrome از منو Add to Home screen و سپس Install را انتخاب کنید.
- آیفون — در Safari از Share گزینهٔ Add to Home Screen را بزنید.
- ویندوز — در Edge یا Chrome از گزینهٔ Install app در منوی مرورگر استفاده کنید.

PDF.js is bundled in index.html with its Apache 2.0 license.

## نسخهٔ ۵

در حالت دوربین زنده، ثبت خودکار اختیاری است. وقتی مرز مشخص نیست عکس کامل را بررسی کنید. به‌کمک «قبل و بعد» و «ویرایش کادر» گوشه‌ها را کنترل کنید. حالت‌های فاکتور، رسید بانکی و سند حسابداری نور و رنگ را به‌صورت محلی تنظیم می‌کنند. خروجی استخراج متن را با اصل سند تطبیق دهید.

The boundary validator uses a logistic classifier trained on synthetic intensity profiles. Reproduce weights with train_edges.py (NumPy and scikit-learn). OCR uses Tesseract.js 6.0.1, tesseract.js-core and fas/eng best_int data from @tesseract.js-data, loaded locally on first use from this site. See ocr/ for license notices.

## نسخهٔ ۶

در حالت خودکار شدت نور هر بخش از کاغذ جداگانه تنظیم می‌شود. در دوربین زنده، ثبت خودکار تا ثابت شدن کادر و بررسی اندازه و وضوح صبر می‌کند. دکمهٔ ثبت دستی همیشه در دسترس است. قبل از چاپ، کادر سبز تصویر کوچک را کنترل کنید و اگر چیزی جا افتاده «عکس کامل» را بزنید.

### Frame detection check

Source: [SmartDoc 2015 Page Detection, ICDAR 2015, Hugging Face mirror](https://huggingface.co/datasets/dronefreak/SmartDoc2015-Page-Detection) (CC BY 4.0). No dataset images are distributed here.

Used 640 × 360 JPEG previews from default/test, offsets 72 + 620k (41 development frames) and 391 + 620k (40 additional frames), k starting at 0. Ground truth scaled from 1920 × 1080. A pass requires the largest Euclidean corner error to be ≤16 px after cyclic vertex matching. Missed detections count as failures. These are frames from the same benchmark, not an independent trial on banking documents or a comparison to another product.

| Set | v5 pass | v6 pass | v6 full frame | v6 outside tolerance |
|---|---:|---:|---:|---:|
| Development |4|36|4|1|
| Additional |1|35|4|1|

## نسخهٔ ۷

کادر نارنجی یک پیشنهاد است. «بررسی» را بزنید و اگر لازم بود «انتخاب با ۴ لمس» را بزنید. از گوشهٔ بالا سمت چپ شروع کنید و ساعت‌گرد پیش بروید، سپس «اعمال کادر» را بزنید. تا پیش از تأیید، برنامه عکس کامل را چاپ می‌کند. در صورت پوشیده شدن نوشته‌ها، وسایل روی کاغذ را بردارید و دوباره عکس بگیرید.

The v6 evaluation above was repeated with the same 16 px rule. Numbers below are automatic passes / outside tolerance / full image retained. Proposals are not automatic passes. Stress frames were used for tuning. The fresh sample uses different offsets in the same data source. Do not combine sets or infer real-world camera accuracy.

| SmartDoc test offsets | v6 | v7 |
|---|---|---|
| Previous 81 combined | 71 / 2 / 8 | 71 / 1 / 9 |
| Clutter stress, 22400 + 103k, k=0…24 | 0 / 5 / 20 | 0 / 0 / 25 |
| Fresh, 203 + 995k, k=0…24 | 19 / 2 / 4 | 18 / 1 / 6 |

## نسخهٔ ۸

پردازش نور روی عکس و PDF یکسان است. برای اسکن دارای اعداد محو، از فهرست پردازش «متن کم‌رنگ» را انتخاب کنید. روشنایی و تیرگی نوشته را برای هر صفحه جدا تنظیم کنید. «تنظیم اولیهٔ نور» این دو کنترل را بدون تغییر کادر صفر می‌کند. حالت «اصلی» اصلاح نور را غیرفعال می‌کند. برای دیدن جزئیات روی پیش‌نمایش و سپس «اندازهٔ واقعی ۱۰۰٪» بزنید.

## نسخهٔ ۹

از «بایگانی و پشتیبان» برای ذخیرهٔ دستی PDF صفحات فعلی یا وارد کردن اصل PDF بدون رمز استفاده کنید. نسخهٔ اصلی فایل‌های واردشده با گزینهٔ «ورود PDF اصلی» دست‌نخورده می‌ماند. ذخیرهٔ صفحات فعلی یک PDF تصویری از نتیجهٔ ویرایش می‌سازد. عکس خام و تاریخچهٔ ویرایش در پشتیبان نیستند. فایل‌های یکسان فقط یک بار ذخیره می‌شوند.

بایگانی در IndexedDB همین مرورگر است و به حساب کاربری وصل نمی‌شود. پاک شدن حافظهٔ سایت یا از دست رفتن دستگاه می‌تواند بایگانی را از بین ببرد. پشتیبان ZIP بدون رمز است. آن را در محل امن دیگری ذخیره و بازیابی آن را کنترل کنید. پیش از حذف هر برنامه، نسخه‌های اصلی خود را جداگانه نگه دارید.

ZIP support uses fflate 0.8.2 with its MIT notice embedded in index.html.

## نسخهٔ وب ۱۱

در دوربین، «چندصفحه‌ای» را فعال کنید. در حالت ثبت خودکار، بعد از تعویض برگه «صفحهٔ بعد» را بزنید. «پایان» دوربین را می‌بندد. در کارت هر صفحه، «فیلتر و زاویهٔ این صفحه» برای تغییر فیلتر و چرخش دقیق در دسترس است. فیلتر اختصاصی با تغییر تنظیم کلی سند باقی می‌ماند.

برای نگهداری اسناد، PDF را ذخیره کنید یا از بایگانی پشتیبان رمزدار بگیرید. رمز فقط از فایل پشتیبان رمزدار محافظت می‌کند. نسخهٔ داخل مرورگر و ZIP معمولی رمزگذاری نمی‌شوند. رمز فراموش‌شده قابل بازیابی نیست.

آزمون ساختگی تشخیص گوشه‌ها، کنتراست، تنظیمات مستقل و دوربین شبیه‌سازی‌شده با Chromium و Playwright پایتون از پوشهٔ پروژه اجرا می‌شود.

```
python tests/scanner.py
```

## نسخهٔ وب ۱۲

در زمینه‌های یکنواخت، اگر روش اول کادری پیدا نکند، برنامه از شکل سطح روشن کاغذ برای تخمین گوشه‌ها کمک می‌گیرد. در صورت مشاهدهٔ فاصلهٔ ممتد بین دو برگهٔ روشن، کادر برای بازبینی پیشنهاد می‌شود. زیر پیش‌نمایش، وضوح تقریبی صفحه در اندازهٔ چاپ انتخابی نمایش داده می‌شود. برای دریافت تصویر پردازش‌شده بدون تبدیل به JPEG از «ذخیرهٔ PNG» استفاده کنید.

آزمون `python tests/quality.py` چهار شکل کاغذ، چهار زاویه و سه روشنایی زمینه را روی تصویر ساختگی ۹۰۰ در ۹۰۰ پیکسلی بررسی می‌کند. حد مجاز خطا ۱۲ پیکسل برای هر گوشه است. پنج نمونهٔ دیگر شامل صفحهٔ خالی، جدول، فاکتور، دایره و دو برگهٔ کنار هم باید بدون برش خودکار باقی بمانند. این مجموعه برای توسعه استفاده شده است و دقت دوربین واقعی را نشان نمی‌دهد.
