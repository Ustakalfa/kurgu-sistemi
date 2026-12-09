#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p bin
mkdir -p .cache/clang .cache/swift .cache/tmp
export CLANG_MODULE_CACHE_PATH="$PWD/.cache/clang"
export SWIFT_MODULE_CACHE_PATH="$PWD/.cache/swift"
export TMPDIR="$PWD/.cache/tmp/"
swiftc -O -parse-as-library -module-cache-path "$PWD/.cache/clang" -framework RealityKit -framework Vision -framework CoreImage -framework ImageIO src/objecapture.swift -o bin/objecapture
echo "Derlendi: bin/objecapture"
