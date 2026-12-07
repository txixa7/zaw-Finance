[app]

title = ZAW Finance
package.name = zawfinance
package.domain = com.zawfinance
source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,atlas,ttf,db
version = 1.3
requirements = python3,kivy
orientation = portrait
fullscreen = 0

# Android build settings for a local test APK
android.api = 35
android.minapi = 23
android.ndk = 29
android.archs = arm64-v8a
android.accept_sdk_license = True

# The current v1.3 backup code writes to /storage/emulated/0/Download.
# Storage access on recent Android versions may require a separate SAF/MediaStore
# implementation; verify Backup/Restore on the APK before relying on it.android.accept_sdk_license = True
android.permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE

[buildozer]

log_level = 2
warn_on_root = 1
