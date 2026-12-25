"""Applies the app settings to the Android files that `flutter create` generates.

Run from the project root, after the `android` folder has been created.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path("android")
MANIFEST = ROOT / "app" / "src" / "main" / "AndroidManifest.xml"

# Google's public TEST AdMob app id. Replace it with your real AdMob app id before publishing.
ADMOB_APP_ID = "ca-app-pub-3940256099942544~3347511713"
APP_LABEL = "Mimi Calculator &amp; Converter"
MIN_SDK = 24

if not MANIFEST.exists():
    sys.exit("ERROR: AndroidManifest.xml not found at " + str(MANIFEST))

text = MANIFEST.read_text(encoding="utf-8")

# 1. Permissions
permissions = ""
for name in (
    "android.permission.INTERNET",
    "android.permission.ACCESS_NETWORK_STATE",
    "android.permission.VIBRATE",
):
    if name not in text:
        permissions += '    <uses-permission android:name="%s"/>\n' % name
if permissions:
    text = text.replace("<application", permissions + "    <application", 1)

# 2. App name shown under the launcher icon
text = re.sub(
    r'(<application[^>]*?android:label=")[^"]*(")',
    lambda m: m.group(1) + APP_LABEL + m.group(2),
    text,
    count=1,
)

# 3. Links that the app opens (privacy policy page, e-mail, Play Store)
intents = (
    '        <intent><action android:name="android.intent.action.VIEW"/><data android:scheme="https"/></intent>\n'
    '        <intent><action android:name="android.intent.action.VIEW"/><data android:scheme="mailto"/></intent>\n'
    '        <intent><action android:name="android.intent.action.VIEW"/><data android:scheme="market"/></intent>\n'
)
if "<queries>" in text:
    text = text.replace("<queries>", "<queries>\n" + intents, 1)
else:
    text = text.replace("<application", "    <queries>\n" + intents + "    </queries>\n    <application", 1)

# 4. AdMob app id
if "com.google.android.gms.ads.APPLICATION_ID" not in text:
    meta = (
        '        <meta-data\n'
        '            android:name="com.google.android.gms.ads.APPLICATION_ID"\n'
        '            android:value="%s"/>\n' % ADMOB_APP_ID
    )
    text = text.replace("</application>", meta + "    </application>", 1)

MANIFEST.write_text(text, encoding="utf-8")
print("AndroidManifest.xml updated")

# 5. Minimum Android version (needed by the ads package)
done = False
for gradle_name in ("build.gradle.kts", "build.gradle"):
    gradle = ROOT / "app" / gradle_name
    if not gradle.exists():
        continue
    source = gradle.read_text(encoding="utf-8")

    def replace(match):
        return "minSdk = %d" % MIN_SDK if "=" in match.group(0) else "minSdkVersion %d" % MIN_SDK

    updated, count = re.subn(r"minSdk(?:Version)?\s*=?\s*flutter\.minSdkVersion", replace, source)
    if count:
        gradle.write_text(updated, encoding="utf-8")
        print("%s updated, minSdk is now %d" % (gradle_name, MIN_SDK))
        done = True
if not done:
    print("WARNING: could not find the minSdk line, the default minimum Android version stays")
