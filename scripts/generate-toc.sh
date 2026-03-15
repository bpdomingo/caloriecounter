#!/bin/bash
# Generate table of contents for all markdown files in docs/
# Uses UV to manage Python dependencies (mdformat + mdformat-toc)

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "Generating table of contents for all markdown files..."
echo "Project root: $PROJECT_ROOT"
echo ""

# Check if UV is installed
if ! command -v uv &> /dev/null; then
    echo "Error: UV is not installed."
    echo "Install it with: curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo "Or via Homebrew: brew install uv"
    exit 1
fi

# Ensure dependencies are installed via UV
cd "$PROJECT_ROOT"
echo "Installing/updating dependencies with UV..."
uv sync --extra dev 2>&1 || {
    echo "Warning: uv sync failed. Trying to install mdformat-toc directly..."
    uv pip install mdformat-toc 2>&1 || {
        echo "Error: Could not install mdformat-toc."
        echo "Make sure you have network access and UV is properly configured."
        exit 1
    }
}

# Use UV to run mdformat
echo ""
echo "Generating TOCs..."
find docs -name "*.md" -type f ! -name ".mdformat-toc-placeholder.md" | while read -r file; do
    echo "Processing: $file"
    uv run mdformat "$file"
done

echo ""
echo "Done! Table of contents generated for all markdown files."
echo ""
echo "Note: Make sure your markdown files have a <!-- mdformat-toc --> or <!-- toc --> placeholder"
echo "where you want the table of contents to appear."
