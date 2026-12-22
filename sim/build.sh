#!/bin/sh
# Rebuild both simulators after you change cycle.h. The browser one needs clang.
set -e; cd "$(dirname "$0")/.."
g++ -std=c++17 -O2 -Wall sim/main.cpp -o washsim && ./washsim test
if command -v clang >/dev/null; then
  clang --target=wasm32 -std=c++17 -O2 -nostdlib -ffreestanding -fno-exceptions -Wl,--no-entry -Wl,--export=load -Wl,--export=tick -Wl,--export=set -Wl,--export=get -o sim/sim.wasm -x c++ sim/wasm.cpp
fi
python3 design/build.py
