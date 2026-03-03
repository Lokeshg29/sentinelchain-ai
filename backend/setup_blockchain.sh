#!/bin/bash

# Blockchain Integration Setup Script
# This script helps set up the Algorand blockchain integration

echo "🔧 Setting up Algorand Blockchain Integration..."
echo ""

# Check if .env exists
if [ -f ".env" ]; then
    echo "✅ .env file found"
else
    echo "⚠️  .env file not found"
    echo "📝 Creating .env from template..."
    cp .env.example .env
    echo "✅ Created .env file"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your ALGORAND_MNEMONIC"
    echo "   nano .env"
    echo ""
fi

# Check if contracts directory exists
if [ -d "../../contracts" ]; then
    echo "✅ Contracts directory found"
else
    echo "❌ Contracts directory not found at ../../contracts"
    echo "   Make sure you're running this from the backend directory"
    exit 1
fi

# Check if ARC56 spec exists
if [ -f "../../contracts/RiskPassportApp.arc56.json" ]; then
    echo "✅ Contract ARC56 spec found"
else
    echo "❌ RiskPassportApp.arc56.json not found"
    echo "   Expected at: ../../contracts/RiskPassportApp.arc56.json"
    exit 1
fi

# Install Python dependencies
echo ""
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your ALGORAND_MNEMONIC"
echo "2. Run: python main.py"
echo "3. Check logs for blockchain connection status"
echo ""
echo "Test endpoints:"
echo "  - Health: http://localhost:8000/health"
echo "  - Blockchain stats: http://localhost:8000/blockchain/stats"
echo "  - Blockchain logs: http://localhost:8000/blockchain"
