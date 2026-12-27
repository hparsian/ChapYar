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
