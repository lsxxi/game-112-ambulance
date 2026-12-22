#!/bin/bash
# imp.sh   re-import changed assets, print script errors
cd "$(dirname "$0")/.."; . tools_dev/ortam.sh; timeout 110 "$G" --headless --path . --import 2>&1 | grep -iE "error|at:" | sort | uniq -c | head -${1:-20}
