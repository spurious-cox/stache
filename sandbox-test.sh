#!/bin/zsh
# Make a SANDBOXED test copy of Stache.app from dist/Stache.app — v1.2.0
#
# v1.2.0 removes the bundled OpenSSL as build-mas.sh does.
#
# v1.1.0 sets the Info.plist key StacheAppStore, which turns on the App Store
# edition in stache.py (no updates, command line, Finder location or login item).
#
# A trial of the Mac App Store build: the app runs inside the App Sandbox, as
# the App Store requires, under a separate bundle id so it never touches the
# real Stache's data, LaunchAgent or /Applications copy. Nothing is installed.
#
#   ./sandbox-test.sh        writes sandbox-test/Stache.app
#   open sandbox-test/Stache.app
set -e
cd "${0:A:h}"

# Apple Development certificate, selected by hash (see build.sh).
SIGN_ID="6448B80DAC9E6F49363B3961E611B3649CD330DD"
SRC="dist/Stache.app"
OUT="sandbox-test/Stache.app"
[[ -d "$SRC" ]] || { echo "error: $SRC not found; run ./build.sh --no-install first" >&2; exit 1; }

rm -rf sandbox-test && mkdir sandbox-test
ditto "$SRC" "$OUT"
# The bundled Python ships OpenSSL for its ssl and hashlib modules.  Stache uses
# neither for anything it needs (AES is Apple's CommonCrypto; SHA-256 and HMAC fall
# back to Python's built-in implementations), so the App Store edition leaves OpenSSL
# out and carries no encryption code of its own.
rm -rf "$OUT"/Contents/Frameworks/libssl*.dylib "$OUT"/Contents/Frameworks/libcrypto*.dylib \
      "$OUT"/Contents/Resources/lib/python*/lib-dynload/_ssl*.so \
      "$OUT"/Contents/Resources/lib/python*/lib-dynload/_hashlib*.so \
      "$OUT"/Contents/Resources/openssl.ca
plutil -replace CFBundleIdentifier -string com.timmccoy.stache.sbtest "$OUT/Contents/Info.plist"
plutil -insert StacheAppStore -bool true "$OUT/Contents/Info.plist"
plutil -replace CFBundleName -string "Stache SB" "$OUT/Contents/Info.plist"

cat > sandbox-test/sandbox.entitlements <<'X'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>com.apple.security.app-sandbox</key>
	<true/>
	<key>com.apple.security.files.user-selected.read-write</key>
	<true/>
	<key>com.apple.security.cs.allow-unsigned-executable-memory</key>
	<true/>
	<key>com.apple.security.cs.allow-jit</key>
	<true/>
	<key>com.apple.security.cs.disable-library-validation</key>
	<true/>
</dict>
</plist>
X

find "$OUT" -type f -print0 | while IFS= read -r -d $'\0' f; do
    if file -b "$f" 2>/dev/null | grep -q 'Mach-O'; then
        codesign --force --timestamp --options runtime --sign "$SIGN_ID" "$f" 2>/dev/null || true
    fi
done
codesign --force --timestamp --options runtime \
    --entitlements sandbox-test/sandbox.entitlements --sign "$SIGN_ID" "$OUT"
codesign --verify --deep --strict "$OUT"
codesign -d --entitlements - "$OUT" 2>/dev/null | grep -c app-sandbox | sed 's/^/app-sandbox entitlement present: /'
