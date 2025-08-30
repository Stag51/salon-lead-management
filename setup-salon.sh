#!/bin/bash

# Salon-Specific Setup Script for Lead Management Platform
# This script configures the platform specifically for salon businesses

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to get user input with default value
get_input() {
    local prompt="$1"
    local default="$2"
    local var_name="$3"
    
    if [ -n "$default" ]; then
        read -p "$prompt [$default]: " input
        eval "$var_name=\${input:-$default}"
    else
        read -p "$prompt: " input
        eval "$var_name=\$input"
    fi
}

# Function to validate email
validate_email() {
    local email="$1"
    if [[ $email =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$ ]]; then
        return 0
    else
        return 1
    fi
}

# Function to validate phone number
validate_phone() {
    local phone="$1"
    if [[ $phone =~ ^\+?[0-9\s\-\(\)]+$ ]]; then
        return 0
    else
        return 1
    fi
}

# Welcome message
echo -e "${GREEN}"
cat << "EOF"
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║    🏪 Salon Lead Management Platform Setup                  ║
║                                                              ║
║    AI-Powered Lead Management & Automation for Salons       ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

print_status "Welcome to the Salon Lead Management Platform setup!"
print_status "This script will configure the platform specifically for your salon business."
echo

# Check system requirements
print_status "Checking system requirements..."

if ! command_exists docker; then
    print_error "Docker is not installed. Please install Docker first."
    print_status "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command_exists docker-compose; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    print_status "Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

print_success "System requirements met!"

# Check if Docker is running
if ! docker info >/dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

print_success "Docker is running!"

# Salon configuration
echo
print_status "Let's configure your salon settings..."
echo

# Get salon information
get_input "Enter your salon name" "Beauty Haven Salon" SALON_NAME
get_input "Enter your salon description" "Professional hair and beauty services" SALON_DESCRIPTION

# Get contact information
while true; do
    get_input "Enter your salon email address" "" SALON_EMAIL
    if validate_email "$SALON_EMAIL"; then
        break
    else
        print_warning "Please enter a valid email address."
    fi
done

while true; do
    get_input "Enter your salon phone number (with country code)" "+49 30 12345678" SALON_PHONE
    if validate_phone "$SALON_PHONE"; then
        break
    else
        print_warning "Please enter a valid phone number."
    fi
done

get_input "Enter your salon website (optional)" "" SALON_WEBSITE

# Get address information
echo
print_status "Enter your salon address:"
get_input "Street address" "Musterstraße 123" SALON_STREET
get_input "City" "Berlin" SALON_CITY
get_input "State/Province" "Berlin" SALON_STATE
get_input "Postal code" "10115" SALON_POSTAL_CODE
get_input "Country" "Germany" SALON_COUNTRY

# Get business settings
echo
print_status "Business settings:"
get_input "Currency (EUR, USD, etc.)" "EUR" SALON_CURRENCY
get_input "Language (de, en, etc.)" "de" SALON_LANGUAGE
get_input "Timezone" "Europe/Berlin" SALON_TIMEZONE

# Get working hours
echo
print_status "Working hours configuration:"
print_status "Default salon hours: Mon-Fri 9:00-19:00, Sat 9:00-17:00, Sun closed"
get_input "Use default working hours? (y/n)" "y" USE_DEFAULT_HOURS

if [[ $USE_DEFAULT_HOURS =~ ^[Yy]$ ]]; then
    WORKING_HOURS='{
      "monday": {"open": "09:00", "close": "19:00", "break_start": "12:00", "break_end": "13:00"},
      "tuesday": {"open": "09:00", "close": "19:00", "break_start": "12:00", "break_end": "13:00"},
      "wednesday": {"open": "09:00", "close": "19:00", "break_start": "12:00", "break_end": "13:00"},
      "thursday": {"open": "09:00", "close": "19:00", "break_start": "12:00", "break_end": "13:00"},
      "friday": {"open": "09:00", "close": "19:00", "break_start": "12:00", "break_end": "13:00"},
      "saturday": {"open": "09:00", "close": "17:00", "break_start": "12:00", "break_end": "13:00"},
      "sunday": {"open": null, "close": null}
    }'
else
    print_warning "You'll need to configure working hours manually in the .env file."
    WORKING_HOURS='{}'
fi

# Get stylist information
echo
print_status "Stylist configuration:"
get_input "Number of stylists" "3" STYLIST_COUNT

STYLISTS='['
for i in $(seq 1 $STYLIST_COUNT); do
    echo
    get_input "Stylist $i name" "Stylist $i" STYLIST_NAME
    get_input "Stylist $i specialties (comma-separated)" "haircut,coloring" STYLIST_SPECIALTIES
    get_input "Stylist $i max appointments per day" "8" STYLIST_MAX_APPOINTMENTS
    
    # Convert specialties to array format
    SPECIALTIES_ARRAY=$(echo "$STYLIST_SPECIALTIES" | sed 's/,/","/g' | sed 's/^/["/' | sed 's/$/"]/')
    
    STYLISTS="$STYLISTS{\"id\": $i, \"name\": \"$STYLIST_NAME\", \"specialties\": $SPECIALTIES_ARRAY, \"max_appointments_per_day\": $STYLIST_MAX_APPOINTMENTS}"
    
    if [ $i -lt $STYLIST_COUNT ]; then
        STYLISTS="$STYLISTS,"
    fi
done
STYLISTS="$STYLISTS]"

# Get notification preferences
echo
print_status "Notification settings:"
get_input "Enable email notifications? (y/n)" "y" EMAIL_ENABLED
get_input "Enable SMS notifications? (y/n)" "n" SMS_ENABLED

if [[ $EMAIL_ENABLED =~ ^[Yy]$ ]]; then
    get_input "SMTP host" "smtp.gmail.com" SMTP_HOST
    get_input "SMTP username" "$SALON_EMAIL" SMTP_USERNAME
    get_input "SMTP password" "" SMTP_PASSWORD
    print_warning "You'll need to configure your email password in the .env file."
fi

if [[ $SMS_ENABLED =~ ^[Yy]$ ]]; then
    print_warning "SMS configuration requires a provider like Twilio. You'll need to configure this manually."
fi

# Create .env file
echo
print_status "Creating configuration file..."

# Copy the salon-specific template
if [ -f "salon.env.example" ]; then
    cp salon.env.example .env
else
    cp env.example .env
fi

# Update .env with salon-specific values
sed -i "s/BUSINESS_NAME=.*/BUSINESS_NAME=\"$SALON_NAME\"/" .env
sed -i "s/BUSINESS_DESCRIPTION=.*/BUSINESS_DESCRIPTION=\"$SALON_DESCRIPTION\"/" .env
sed -i "s/BUSINESS_EMAIL=.*/BUSINESS_EMAIL=\"$SALON_EMAIL\"/" .env
sed -i "s/BUSINESS_PHONE=.*/BUSINESS_PHONE=\"$SALON_PHONE\"/" .env
sed -i "s/BUSINESS_WEBSITE=.*/BUSINESS_WEBSITE=\"$SALON_WEBSITE\"/" .env
sed -i "s/BUSINESS_ADDRESS_STREET=.*/BUSINESS_ADDRESS_STREET=\"$SALON_STREET\"/" .env
sed -i "s/BUSINESS_ADDRESS_CITY=.*/BUSINESS_ADDRESS_CITY=\"$SALON_CITY\"/" .env
sed -i "s/BUSINESS_ADDRESS_STATE=.*/BUSINESS_ADDRESS_STATE=\"$SALON_STATE\"/" .env
sed -i "s/BUSINESS_ADDRESS_POSTAL_CODE=.*/BUSINESS_ADDRESS_POSTAL_CODE=\"$SALON_POSTAL_CODE\"/" .env
sed -i "s/BUSINESS_ADDRESS_COUNTRY=.*/BUSINESS_ADDRESS_COUNTRY=\"$SALON_COUNTRY\"/" .env
sed -i "s/BUSINESS_CURRENCY=.*/BUSINESS_CURRENCY=\"$SALON_CURRENCY\"/" .env
sed -i "s/BUSINESS_LANGUAGE=.*/BUSINESS_LANGUAGE=\"$SALON_LANGUAGE\"/" .env
sed -i "s/BUSINESS_TIMEZONE=.*/BUSINESS_TIMEZONE=\"$SALON_TIMEZONE\"/" .env

# Update working hours
sed -i "s|BUSINESS_WORKING_HOURS=.*|BUSINESS_WORKING_HOURS='$WORKING_HOURS'|" .env

# Update stylists
sed -i "s|SALON_STYLISTS=.*|SALON_STYLISTS='$STYLISTS'|" .env

# Update email settings
if [[ $EMAIL_ENABLED =~ ^[Yy]$ ]]; then
    sed -i "s/SMTP_HOST=.*/SMTP_HOST=\"$SMTP_HOST\"/" .env
    sed -i "s/SMTP_USERNAME=.*/SMTP_USERNAME=\"$SMTP_USERNAME\"/" .env
    sed -i "s/EMAIL_FROM_NAME=.*/EMAIL_FROM_NAME=\"$SALON_NAME\"/" .env
    sed -i "s/EMAIL_FROM_ADDRESS=.*/EMAIL_FROM_ADDRESS=\"$SALON_EMAIL\"/" .env
    sed -i "s/EMAIL_REPLY_TO=.*/EMAIL_REPLY_TO=\"$SALON_EMAIL\"/" .env
fi

# Update notification settings
if [[ $EMAIL_ENABLED =~ ^[Yy]$ ]]; then
    sed -i "s/NOTIFICATION_EMAIL_ENABLED=.*/NOTIFICATION_EMAIL_ENABLED=true/" .env
else
    sed -i "s/NOTIFICATION_EMAIL_ENABLED=.*/NOTIFICATION_EMAIL_ENABLED=false/" .env
fi

if [[ $SMS_ENABLED =~ ^[Yy]$ ]]; then
    sed -i "s/NOTIFICATION_SMS_ENABLED=.*/NOTIFICATION_SMS_ENABLED=true/" .env
else
    sed -i "s/NOTIFICATION_SMS_ENABLED=.*/NOTIFICATION_SMS_ENABLED=false/" .env
fi

print_success "Configuration file created!"

# Create necessary directories
print_status "Creating necessary directories..."
mkdir -p uploads/salon_photos
mkdir -p uploads/customer_photos
mkdir -p uploads/service_photos
mkdir -p logs
mkdir -p backend/app/ml/models
mkdir -p backend/app/ml/data

print_success "Directories created!"

# Build and start services
echo
print_status "Building and starting services..."
print_status "This may take a few minutes on first run..."

# Build images
docker-compose build

# Start services
docker-compose up -d

# Wait for services to be ready
print_status "Waiting for services to be ready..."

# Wait for database
print_status "Waiting for database..."
until docker-compose exec -T postgres pg_isready -U salon_user -d salon_db >/dev/null 2>&1; do
    sleep 2
done

# Wait for backend
print_status "Waiting for backend..."
until curl -f http://localhost:8000/health >/dev/null 2>&1; do
    sleep 2
done

# Wait for frontend
print_status "Waiting for frontend..."
until curl -f http://localhost:3000 >/dev/null 2>&1; do
    sleep 2
done

print_success "All services are ready!"

# Initialize database with salon data
print_status "Initializing database with salon data..."

# Run database migrations and seed data
docker-compose exec -T backend python -c "
import asyncio
from app.core.database import init_db
from app.services.business_service import BusinessService
from app.services.user_service import UserService
import json
import os

async def initialize_salon():
    await init_db()
    
    # Create business profile
    business_service = BusinessService()
    business_data = {
        'name': '$SALON_NAME',
        'description': '$SALON_DESCRIPTION',
        'email': '$SALON_EMAIL',
        'phone': '$SALON_PHONE',
        'website': '$SALON_WEBSITE',
        'address_street': '$SALON_STREET',
        'address_city': '$SALON_CITY',
        'address_state': '$SALON_STATE',
        'address_postal_code': '$SALON_POSTAL_CODE',
        'address_country': '$SALON_COUNTRY',
        'currency': '$SALON_CURRENCY',
        'language': '$SALON_LANGUAGE',
        'timezone': '$SALON_TIMEZONE',
        'working_hours': json.loads('$WORKING_HOURS'),
        'services': json.loads(os.getenv('BUSINESS_SERVICES', '[]'))
    }
    
    await business_service.create_business(business_data)
    
    # Create admin user
    user_service = UserService()
    admin_data = {
        'email': '$SALON_EMAIL',
        'password': 'admin123',
        'first_name': 'Admin',
        'last_name': '$SALON_NAME',
        'role': 'admin',
        'is_active': True
    }
    
    await user_service.create_user(admin_data)
    print('Salon initialization completed!')

asyncio.run(initialize_salon())
"

print_success "Database initialized with salon data!"

# Final instructions
echo
echo -e "${GREEN}╔══════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║                    🎉 Setup Complete! 🎉                    ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════════════════════════╝${NC}"
echo

print_success "Your salon Lead Management Platform is now ready!"
echo

print_status "Access your platform:"
echo -e "  🌐 Frontend: ${BLUE}http://localhost:3000${NC}"
echo -e "  🔧 Backend API: ${BLUE}http://localhost:8000${NC}"
echo -e "  📚 API Documentation: ${BLUE}http://localhost:8000/docs${NC}"
echo

print_status "Default login credentials:"
echo -e "  📧 Email: ${YELLOW}$SALON_EMAIL${NC}"
echo -e "  🔑 Password: ${YELLOW}admin123${NC}"
echo

print_warning "Important: Change the default password after first login!"
echo

print_status "Next steps:"
echo "  1. Log in to the admin dashboard"
echo "  2. Customize your salon profile"
echo "  3. Add your stylists and services"
echo "  4. Configure your lead intake form"
echo "  5. Set up email/SMS notifications"
echo "  6. Test the booking workflow"
echo

print_status "Useful commands:"
echo -e "  📊 View logs: ${BLUE}docker-compose logs -f${NC}"
echo -e "  🛑 Stop services: ${BLUE}docker-compose down${NC}"
echo -e "  🔄 Restart services: ${BLUE}docker-compose restart${NC}"
echo -e "  📁 View files: ${BLUE}docker-compose exec backend ls -la${NC}"
echo

print_status "Need help?"
echo -e "  📖 Documentation: ${BLUE}README.md${NC}"
echo -e "  🏪 Salon Guide: ${BLUE}SALON_SETUP.md${NC}"
echo -e "  🚀 Deployment: ${BLUE}DEPLOYMENT.md${NC}"
echo

print_success "Your salon is now ready to capture leads and grow your business! 🏪✨"
echo
