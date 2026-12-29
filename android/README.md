Android 8+ • signed APK build
Run bash build.sh with SDK36 (Android platform 36 directory), BUILD36 (build-tools 36), optional ECJ jar, OUT, KEYSTORE and PASSFILE. Keep signing credentials outside git and retain a secure backup for updates.
Increment versionCode and versionName before each release. Publish the signed APK to branch android-downloads at <versionCode>/ChapYar.apk and create the latest stable release tagged android-<versionCode>. Changing the website alone does not update Android.
The app checks GitHub Releases on launch at most once per day after a successful check, or on request. Only the release URL is requested. Documents remain local unless shared. Download and installation require user action.
