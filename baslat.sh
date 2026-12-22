#!/usr/bin/env bash
# 112 Ambulans - Linux / macOS baslatici
# Godot motoru yoksa resmi GitHub surumunden bir kereye mahsus indirir,
# SHA-512 ile dogrular, proje dosyalarini hazirlar ve oyunu acar.
# Calistirma:  bash baslat.sh
set -euo pipefail

SURUM="4.7.2-stable"
DIZIN="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MOTOR="$DIZIN/motor"

case "$(uname -s)-$(uname -m)" in
  Linux-x86_64)
    ZIP="Godot_v${SURUM}_linux.x86_64.zip"
    SHA="9aa00f7a605200940bce3027a567b782f49bd8e940dd06ae9e987bd65aee1b1467edd56ed84fcdcbdd44354bf613bdbb4e5d2913e925850368e150c59ed54c65"
    EXE="$MOTOR/Godot_v${SURUM}_linux.x86_64" ;;
  Linux-aarch64|Linux-arm64)
    ZIP="Godot_v${SURUM}_linux.arm64.zip"
    SHA="dd59918da086bd49bde2f5450b5e567ff8650cbde9abbd7b8f4ca1197ff8c609baa38834666d032deafb47099078d7822279e2a0e06e5665745468f26533e7e2"
    EXE="$MOTOR/Godot_v${SURUM}_linux.arm64" ;;
  Darwin-*)
    ZIP="Godot_v${SURUM}_macos.universal.zip"
    SHA="38aa16e5bba2083941fc5b3e54be0089bd4cc35e32415f5b9fd9a8a6a7b9818255d44532ea8ef94b5aef56c4b407c2d634fa4f657e4ebe681ebbf59b7bac69ca"
    EXE="$MOTOR/Godot.app/Contents/MacOS/Godot" ;;
  *)
    echo "Bu sistem desteklenmiyor: $(uname -s) $(uname -m)"; exit 1 ;;
esac
URL="https://github.com/godotengine/godot/releases/download/${SURUM}/${ZIP}"

sha512_al() {
  if command -v sha512sum >/dev/null 2>&1; then sha512sum "$1" | cut -d' ' -f1
  else shasum -a 512 "$1" | cut -d' ' -f1; fi
}

# 1) Motor yoksa indir, dogrula, ac
if [ ! -x "$EXE" ]; then
  echo "Godot $SURUM motoru bulunamadi. Bir kereye mahsus indiriliyor..."
  mkdir -p "$MOTOR"
  GECICI="$MOTOR/$ZIP.indiriliyor"
  rm -f "$GECICI"
  if command -v curl >/dev/null 2>&1; then
    curl -L --fail --retry 3 --progress-bar -o "$GECICI" "$URL"
  else
    wget -O "$GECICI" "$URL"
  fi
  echo "Dosya dogrulaniyor (SHA-512)..."
  if [ "$(sha512_al "$GECICI")" != "$SHA" ]; then
    rm -f "$GECICI"
    echo "Indirilen dosyanin dogrulamasi tutmadi, dosya silindi. Tekrar deneyin."; exit 1
  fi
  echo "Arsiv aciliyor..."
  if [ "$(uname -s)" = "Darwin" ]; then
    ditto -x -k "$GECICI" "$MOTOR"
  elif command -v unzip >/dev/null 2>&1; then
    unzip -q -o "$GECICI" -d "$MOTOR"
  else
    python3 -m zipfile -e "$GECICI" "$MOTOR"
  fi
  rm -f "$GECICI"
  chmod +x "$EXE"
  xattr -dr com.apple.quarantine "$MOTOR/Godot.app" 2>/dev/null || true
  touch "$MOTOR/_sc_" "$MOTOR/.gdignore"
  [ "$(uname -s)" = "Darwin" ] && touch "$MOTOR/Godot.app/Contents/MacOS/_sc_"
  echo "Motor hazir."
fi

# 2) Ilk calistirmada (veya model degistiyse) proje dosyalarini ice aktar
SCN="$(ls "$DIZIN"/.godot/imported/ambulans.glb-*.scn 2>/dev/null | head -n1 || true)"
if [ -z "$SCN" ] || [ "$DIZIN/models/ambulans.glb" -nt "$SCN" ] || [ ! -f "$DIZIN/.godot/global_script_class_cache.cfg" ]; then
  echo "Oyun dosyalari hazirlaniyor (yalnizca ilk acilista, biraz surebilir)..."
  "$EXE" --headless --path "$DIZIN" --import >/dev/null 2>&1 || true
  if ! ls "$DIZIN"/.godot/imported/ambulans.glb-*.scn >/dev/null 2>&1; then
    echo "Proje dosyalari hazirlanamadi."; exit 1
  fi
fi

# 3) Oyunu ac
echo "Oyun aciliyor..."
exec "$EXE" --path "$DIZIN"
