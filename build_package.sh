#!/bin/bash
# Script to build and package JsonDB

echo "🏗️  Building JsonDB package..."

# Clean previous builds
rm -rf build/ dist/ *.egg-info/

# Build the package
echo "📦 Creating source distribution..."
python -m build --sdist

echo "🎯 Creating wheel distribution..."  
python -m build --wheel

echo "✅ Package built successfully!"
echo ""
echo "📁 Distribution files created:"
ls -la dist/

echo ""
echo "🚀 To install locally:"
echo "   pip install dist/jsondb_python-1.0.0-py3-none-any.whl"
echo ""
echo "📤 To upload to PyPI:"
echo "   twine upload dist/*"
echo ""
echo "📋 Package contents:"
echo "   - JsonDB class with automatic dataclass discovery"
echo "   - Support for all JSON-compatible datatypes"
echo "   - Comprehensive test suite"
echo "   - MIT License for free reuse and repackaging"
