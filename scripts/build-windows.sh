#!/usr/bin/env bash
# Builds the Windows release (.exe) and packs it as dist/planetgen-<version>-windows.zip.
# Needs: rustup target add x86_64-pc-windows-gnu ; mingw-w64 ; zip.
set -euo pipefail
cd "$(dirname "$0")/.."
version="${1:-}"
if [ -z "$version" ]; then version=$(git describe --tags --always --dirty 2>/dev/null || echo dev); fi
target=x86_64-pc-windows-gnu
cargo build --release --target "$target" -p planetgen-app -p planetgen-cli
name="planetgen-$version-windows"
out="dist/$name"
rm -rf "$out" "$out.zip"
mkdir -p "$out/presets"
cp "target/$target/release/planetgen-app.exe" "target/$target/release/planetgen.exe" "$out/"
cp presets/*.json "$out/presets/"
cp docs/LISEZMOI-windows.txt "$out/LISEZMOI.txt"
cd dist
zip -qr "$name.zip" "$name"
echo "dist/$name.zip"
