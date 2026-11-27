#!/bin/zsh
# Remove what a render leaves behind: Remotion's temporary bundles (~3 GB each, in the system temp folder) and raw renders.
find "${TMPDIR:-/tmp}" -maxdepth 1 -name 'remotion-webpack-bundle-*' -mmin +2 -exec rm -rf {} + 2>/dev/null
find "${0:A:h}/../out" -name '*-raw.mp4' -mmin +2 -delete 2>/dev/null
echo "cleaned"
