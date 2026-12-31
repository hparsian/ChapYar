Android 8+ • signed APK build
Run bash build.sh with SDK36 (Android platform 36 directory), BUILD36 (build-tools 36), optional ECJ jar, OUT, KEYSTORE and PASSFILE. Keep signing credentials outside git and retain a secure backup for updates.
Increment versionCode and versionName before each release. Publish the signed APK to branch android-downloads at <versionCode>/ChapYar.apk and create the latest stable release tagged android-<versionCode>. Changing the website alone does not update Android.
The app checks GitHub Releases on launch at most once per day after a successful check, or on request. Only the release URL is requested. Documents remain local unless shared. Download and installation require user action.

### بررسی منوی اشتراک‌گذاری روی گوشی

پس از نصب APK روی گوشی آزمایشی و اتصال مجاز ADB، از ریشهٔ مخزن
`python3 android/check_share_device.py` را اجرا کنید. ابزار برای کاربر جاری
۱۴ ترکیب نوع فایل و ارسال تکی یا گروهی را از مدیر بسته‌ها می‌پرسد.
هیچ فایلی ارسال نمی‌شود. نتیجهٔ Inconclusive به معنی نامشخص بودن آزمون است.
برای بررسی خود منو، از گالری یک عکس و چند عکس ساختگی و از فایل‌منیجر
یک PDF آزمایشی را به اشتراک بگذارید. نمایش چاپیار در فهرست کامل، تعداد و
ترتیب صفحات را در حالت بسته و باز بودن برنامه ثبت کنید.
این آزمون مربوط به APK است. نسخهٔ وب فعلی مقصد اشتراک‌گذاری تعریف نکرده است.
