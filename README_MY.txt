# ZAW Finance Android APK Build

## ပါဝင်သောဖိုင်များ
- `main.py` — ZAW Finance v1.3 source code
- `buildozer.spec` — Android APK build settings
- `Pyidaungsu.ttf` — မြန်မာဖောင့် (ကိုယ်တိုင်ထည့်ရန်)

## မစတင်မီ
1. `Pyidaungsu.ttf` ကို ဒီ folder ထဲသို့ ကူးထည့်ပါ။
2. Windows 11 တွင် WSL2 နှင့် Ubuntu တပ်ဆင်ပါ။
3. Ubuntu terminal ထဲတွင် Buildozer ကို install လုပ်ပါ။

## Ubuntu / WSL2 commands
```bash
sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip python3-virtualenv \
  autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev \
  libtinfo6 cmake libffi-dev libssl-dev automake autopoint gettext

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install buildozer cython
```

Extract this project into Ubuntu's Linux home folder (not `/mnt/c`), then:
```bash
cd ~/ZAW_Finance_Android_Project
buildozer -v android debug
```

The first build downloads Android SDK/NDK and may take a long time.
When complete, the debug APK is normally placed in `bin/`.

## Important
- Do not uninstall the Pydroid test version before verifying the APK.
- APK is a separate app and does not automatically inherit Pydroid's SQLite database.
- Export/restore your data separately. v1.3 currently uses a direct Download-folder path;
  Android scoped-storage behavior must be tested on the APK. Do not assume backup works
  until it is verified on the installed APK.
- For a release/store build, configure a unique signing key and review current Android
  target SDK and storage access requirements.
