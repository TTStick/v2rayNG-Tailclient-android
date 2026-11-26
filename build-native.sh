#!/bin/bash
# Rebuild the native pieces used by the fused v2rayNG + Tailscale app.
#
# Requirements:
#   - Go 1.27.4 (gomobile needs it)
#   - gomobile + gobind in PATH (see below)
#   - Android SDK (platform 37, build-tools 36) and NDK
#   - hev-socks5-tunnel sources (git submodule) at <v2rayNG root>/hev-socks5-tunnel
#   - AndroidLibXrayLite Go sources + assets at builddeps/src/AndroidLibXrayLite
#
# First-time gomobile install:
#   GOPROXY=https://goproxy.cn,direct go install \
#       golang.org/x/mobile/cmd/gomobile@v0.0.0-20261011034528-197770444867
#   GOPROXY=https://goproxy.cn,direct go install \
#       golang.org/x/mobile/cmd/gobind@v0.0.0-20261011034528-197770444867
#   gomobile init
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Works both in the GitHub repo (v2rayNG at root) and in the local staging
# workspace (v2rayNG-master/V2rayNG).
if [[ -d "$ROOT/V2rayNG" ]]; then
  V2RAYNG_HOME="$ROOT"
elif [[ -d "$ROOT/v2rayNG-master/V2rayNG" ]]; then
  V2RAYNG_HOME="$ROOT/v2rayNG-master"
else
  echo "v2rayNG sources not found (expected V2rayNG/ or v2rayNG-master/V2rayNG/)" >&2
  exit 1
fi

SDK="${ANDROID_HOME:-$HOME/Library/Android/sdk}"
NDK="${ANDROID_NDK_HOME:-$SDK/ndk/28.2.13676358}"
APP_LIBS="$V2RAYNG_HOME/V2rayNG/app/libs"
ABI="${ABI:-arm64-v8a}"
GOMOBILE_TARGET="${GOMOBILE_TARGET:-android/arm64}"

if [[ ! -d "$V2RAYNG_HOME/hev-socks5-tunnel/src" ]]; then
  echo "hev-socks5-tunnel submodule is empty; run: git submodule update --init --recursive" >&2
  exit 1
fi

export ANDROID_HOME="$SDK"
export ANDROID_NDK_HOME="$NDK"
export GOPROXY="${GOPROXY:-https://goproxy.cn,direct}"
export GOSUMDB=off
export GOTOOLCHAIN=local
export PATH="$HOME/go/bin:$PATH"

echo "== hev-socks5-tunnel ($ABI) =="
(
  cd "$V2RAYNG_HOME"
  NDK_HOME="$NDK" ABIS="$ABI" bash compile-hevtun.sh
)
mkdir -p "$APP_LIBS/$ABI"
cp -f "$V2RAYNG_HOME"/libs/"$ABI"/*.so "$APP_LIBS/$ABI"/

echo "== combined Xray + tsbridge AAR =="
# Keep the app's copy of the Go bridge in sync with the canonical source.
for f in "$ROOT"/tailscale-android-main/libtailnet/*.go; do
  case "$(basename "$f")" in
    *_test.go) continue ;;
  esac
  cp -f "$f" "$ROOT/builddeps/src/combined/tsbridge/"
done

# gomobile includes the package's assets/ directory. The combined module does
# not commit them (they are identical to AndroidLibXrayLite's assets), so copy
# them in before binding.
mkdir -p "$ROOT/builddeps/src/combined/assets"
cp -R "$ROOT/builddeps/src/AndroidLibXrayLite/assets/." \
      "$ROOT/builddeps/src/combined/assets/"

(
  cd "$ROOT/builddeps/src/combined"
  go build ./ ./tsbridge/
  gomobile bind -v -target "$GOMOBILE_TARGET" -androidapi 24 -trimpath \
    -ldflags='-s -w -buildid= -checklinkname=0' \
    -o "$APP_LIBS/libv2ray.aar" ./ ./tsbridge
)

echo "== done =="
ls -lh "$APP_LIBS" "$APP_LIBS/$ABI"
