#!/bin/zsh
# Build the Mac App Store edition of Stache: a sandboxed, Apple Distribution
# signed Stache.app and an installer package for App Store Connect — v1.0.3
#
# v1.0.1 signs every executable in Contents/MacOS (python as well as Stache)
# with the sandbox entitlements; App Store Connect rejects one without them.
#
# v1.0.3 removes the bundled OpenSSL (libssl, libcrypto, _ssl, _hashlib).
#
# v1.0.2 clears extended attributes (com.apple.quarantine on the downloaded
# profile is error 91109) before signing, and signs the nested python with
# sandbox entitlements only: an application identifier without its own
# profile is TestFlight warning 90885.
#
# Starts from dist/Stache.app (run ./build.sh --no-install first), gives it the
# App Store bundle id, the StacheAppStore key (see APP_STORE in stache.py), the
# provisioning profile and the sandbox entitlements, signs every Mach-O with the
# Apple Distribution certificate, and wraps the app in a package signed with the
# Mac Installer Distribution certificate.  Certificates are selected by SHA-1
# hash, as in build.sh.  Nothing is installed or uploaded.
#
#   ./build-mas.sh      writes mas/Stache.app and mas/Stache-MAS-<version>.pkg
set -e
cd "${0:A:h}"

APP_ID="9D010204B40F8E2DB9EF55E7ACEF119AB182F7E9"      # Apple Distribution
INSTALLER_ID="7B5F6343AF67F843077DA62DFFC4E7DE5C700FCA" # 3rd Party Mac Developer Installer
TEAM="RUDN8D7ZN9"
BUNDLE="com.timmccoy.stache.mas"
PROFILE="mas-profile/Stache_MAS.provisionprofile"
SRC="dist/Stache.app"
OUT="mas/Stache.app"

[[ -d "$SRC" ]] || { echo "error: $SRC not found; run ./build.sh --no-install first" >&2; exit 1; }
[[ -f "$PROFILE" ]] || { echo "error: $PROFILE not found" >&2; exit 1; }
for id in $APP_ID $INSTALLER_ID; do
    security find-identity -v | grep -q "$id" || { echo "error: identity $id not in keychain" >&2; exit 1; }
done

rm -rf mas && mkdir mas
ditto "$SRC" "$OUT"
# Re-seal nothing from the Developer ID build: strip its signatures first.
find "$OUT" -type f -print0 | while IFS= read -r -d $'\0' f; do
    file -b "$f" 2>/dev/null | grep -q 'Mach-O' && codesign --remove-signature "$f" 2>/dev/null || true
done

# The bundled Python ships OpenSSL for its ssl and hashlib modules.  Stache uses
# neither for anything it needs (AES is Apple's CommonCrypto; SHA-256 and HMAC fall
# back to Python's built-in implementations), so the App Store edition leaves OpenSSL
# out and carries no encryption code of its own.
rm -rf "$OUT"/Contents/Frameworks/libssl*.dylib "$OUT"/Contents/Frameworks/libcrypto*.dylib \
      "$OUT"/Contents/Resources/lib/python*/lib-dynload/_ssl*.so \
      "$OUT"/Contents/Resources/lib/python*/lib-dynload/_hashlib*.so \
      "$OUT"/Contents/Resources/openssl.ca

PL="$OUT/Contents/Info.plist"
plutil -replace CFBundleIdentifier -string "$BUNDLE" "$PL"
plutil -replace StacheAppStore -bool true "$PL" 2>/dev/null || plutil -insert StacheAppStore -bool true "$PL"
plutil -replace LSApplicationCategoryType -string public.app-category.productivity "$PL" 2>/dev/null \
    || plutil -insert LSApplicationCategoryType -string public.app-category.productivity "$PL"
plutil -replace ITSAppUsesNonExemptEncryption -bool false "$PL" 2>/dev/null \
    || plutil -insert ITSAppUsesNonExemptEncryption -bool false "$PL"
cp "$PROFILE" "$OUT/Contents/embedded.provisionprofile"
# Nothing may carry com.apple.quarantine or other attributes into the package.
xattr -cr "$OUT"

cat > mas/Nested.entitlements <<X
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

cat > mas/Stache.entitlements <<X
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>com.apple.application-identifier</key>
	<string>$TEAM.$BUNDLE</string>
	<key>com.apple.developer.team-identifier</key>
	<string>$TEAM</string>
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

echo "==> signing inner binaries"
find "$OUT" -type f -print0 | while IFS= read -r -d $'\0' f; do
    if file -b "$f" 2>/dev/null | grep -q 'Mach-O'; then
        codesign --force --timestamp --options runtime --sign "$APP_ID" "$f" 2>/dev/null || echo "  not signed: $f"
    fi
done
find "$OUT" -name '*.framework' -print0 | xargs -0 -n1 -I{} codesign --force --timestamp --options runtime --sign "$APP_ID" {} 2>/dev/null || true
echo "==> signing the nested executables in Contents/MacOS"
for exe in "$OUT"/Contents/MacOS/*(.); do
    [[ "${exe:t}" == "Stache" ]] && continue      # the main executable: sealed with the app below
    if file -b "$exe" | grep -q Mach-O; then
        codesign --force --timestamp --options runtime --entitlements mas/Nested.entitlements --sign "$APP_ID" "$exe"
    fi
done
echo "==> sealing the app"
codesign --force --timestamp --options runtime --entitlements mas/Stache.entitlements --sign "$APP_ID" "$OUT"
codesign --verify --deep --strict "$OUT"

VERSION=$(plutil -extract CFBundleShortVersionString raw "$PL")
PKG="mas/Stache-MAS-$VERSION.pkg"
echo "==> packaging $PKG"
productbuild --component "$OUT" /Applications --sign "$INSTALLER_ID" "$PKG"
pkgutil --check-signature "$PKG" | head -4
echo "built $PKG"
