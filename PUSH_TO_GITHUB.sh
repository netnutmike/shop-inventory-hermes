#!/bin/bash

# Push scaffold to GitHub

cd ~/temp_scaffold

echo "📦 Initializing git repository..."
git init
git add .
git commit -m "Initial scaffold: documentation, skill structure, Stockkeeper agent config

- README with overview
- GETTING_STARTED.md setup guide
- CONTRIBUTING.md for future collaborators
- TROUBLESHOOTING.md for common issues
- Stockkeeper agent definition
- Inventory automation skill structure
- Configuration template for shops
- .gitignore with safe defaults"

echo "🔗 Adding GitHub remote..."
git remote add origin https://github.com/netnutmike/shop-inventory-hermes.git

echo "🌳 Setting branch to main..."
git branch -M main

echo "🚀 Pushing to GitHub..."
git push -u origin main

echo ""
echo "✅ Done! Your repo is now at:"
echo "   https://github.com/netnutmike/shop-inventory-hermes"
echo ""
echo "Next steps:"
echo "  1. Add scripts from Scott's repo (adapted for Hermes)"
echo "  2. Copy TRAPS.md from netnutmike/shop-inventory"
echo "  3. Create example configs"
echo "  4. Create setup scripts"
echo ""
echo "Then keep committing incrementally. This is a template for others."
