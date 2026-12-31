#!/bin/sh
set -eu
mkdir -p dist
cp index.html 404.html style.css app.js dist/
cp -R assets emulator dist/
