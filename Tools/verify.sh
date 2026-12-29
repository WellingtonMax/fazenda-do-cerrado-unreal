#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p Tests/build
"${CXX:-g++}" -std=c++17 -Wall -Wextra -Wpedantic -Werror -O2 Tests/farm_model_test.cpp -o Tests/build/farm_model_test
Tests/build/farm_model_test
python3 Tests/verify_assets.py

python3 Tests/engine_version_test.py
