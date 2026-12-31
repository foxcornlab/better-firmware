#!/bin/sh
set -eu
mkdir -p dist
cp index.html style.css app.js dist/
cp -R assets emulator dist/
