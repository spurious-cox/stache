#!/bin/zsh
# Upload the Mac App Store package to App Store Connect — v2.0.0
#
#   ./upload-mas.sh              validate, then upload mas/Stache-MAS-<version>.pkg
#   ./upload-mas.sh --validate   validate only
#
# Uses Apple's altool with an App Store Connect API key, so there is no password.
# One-time setup, done in App Store Connect (Users and Access > Integrations >
# App Store Connect API): generate a key with the App Manager role and download the
# .p8 once.  Then put it where altool looks for it, and keep the Issuer ID beside it:
#
#   mkdir -p ~/.appstoreconnect/private_keys
#   mv ~/Downloads/AuthKey_<KEYID>.p8 ~/.appstoreconnect/private_keys/
#   echo <ISSUER ID> > ~/.appstoreconnect/issuer_id
#
# The key id is read from the .p8 file name and the issuer id from that file, so no
# identifier is written in this script.  Run ./build-mas.sh first.
set -e
cd "${0:A:h}"

APP_ID="6847977716"                    # Stache: Clipboard History in App Store Connect
BUNDLE="com.timmccoy.stache.mas"
APP="mas/Stache.app"
KEYDIR="$HOME/.appstoreconnect/private_keys"
[[ -d "$APP" ]] || { echo "error: $APP not found; run ./build-mas.sh first" >&2; exit 1; }
VERSION=$(plutil -extract CFBundleShortVersionString raw "$APP/Contents/Info.plist")
BUILD=$(plutil -extract CFBundleVersion raw "$APP/Contents/Info.plist")
PKG="mas/Stache-MAS-$VERSION.pkg"
[[ -f "$PKG" ]] || { echo "error: $PKG not found; run ./build-mas.sh first" >&2; exit 1; }

KEYFILE=$(ls "$KEYDIR"/AuthKey_*.p8 2>/dev/null | head -1)
[[ -n "$KEYFILE" ]] || { echo "error: no AuthKey_*.p8 in $KEYDIR; see the setup in this file's header" >&2; exit 1; }
KEYID="${${KEYFILE:t}#AuthKey_}"; KEYID="${KEYID%.p8}"
ISSUER=$(cat "$HOME/.appstoreconnect/issuer_id" 2>/dev/null || true)
[[ -n "$ISSUER" ]] || { echo "error: no issuer id in ~/.appstoreconnect/issuer_id" >&2; exit 1; }

COMMON=(-f "$PKG" -t macos --apple-id "$APP_ID" --bundle-id "$BUNDLE"
        --bundle-version "$BUILD" --bundle-short-version-string "$VERSION"
        --apiKey "$KEYID" --apiIssuer "$ISSUER")

echo "==> validating $PKG (version $VERSION, build $BUILD)"
xcrun altool --validate-app "${COMMON[@]}"
if [[ "$1" == "--validate" ]]; then echo "validated, not uploaded"; exit 0; fi
echo "==> uploading"
xcrun altool --upload-app "${COMMON[@]}"
echo "uploaded $PKG; it appears in App Store Connect after processing"
