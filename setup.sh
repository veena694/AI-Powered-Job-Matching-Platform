#!/bin/bash

# JobMatch Quick Start Script
# This script automates the setup process

set -e

echo "======================================"
echo "JobMatch AI Platform - Quick Setup"
echo "======================================"
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+"
    exit 1
fi

echo "✓ Python found: $(python3 --version)"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate || . venv/Scripts/activate
echo "✓ Virtual environment activated"

# Install dependencies
echo ""
echo "Installing Python dependencies..."
pip install -q -r requirements.txt
echo "✓ Dependencies installed"

# Copy .env file
if [ ! -f ".env" ]; then
    echo ""
    echo "Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created - Please update with your settings"
else
    echo "✓ .env file already exists"
fi

# Run migrations
echo ""
echo "Running database migrations..."
python manage.py migrate
echo "✓ Database migrations completed"

# Create superuser
echo ""
echo "Creating superuser..."
echo "Please enter your admin credentials:"
python manage.py createsuperuser
echo "✓ Superuser created"

# Create initial data
echo ""
echo "Creating initial data..."
python manage.py shell << EOF
from jobs.models import JobCategory

categories = [
    ('Technology', 'technology'),
    ('Finance', 'finance'),
    ('Healthcare', 'healthcare'),
    ('Education', 'education'),
    ('Marketing', 'marketing'),
    ('Sales', 'sales'),
    ('Operations', 'operations'),
    ('HR', 'hr'),
]

for name, slug in categories:
    JobCategory.objects.get_or_create(name=name, defaults={'slug': slug})
    
print("✓ Job categories created")
EOF

echo ""
echo "======================================"
echo "✓ Setup Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Update .env with your configuration"
echo "2. Start PostgreSQL: psql -U postgres"
echo "3. Start Redis: redis-server"
echo "4. Run: python manage.py runserver"
echo "5. Visit: http://localhost:8000/api/"
echo ""
echo "For Docker setup, run:"
echo "  docker-compose up --build"
echo ""
