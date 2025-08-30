#!/bin/bash

# Salon Lead Management Platform Demo Script
# This script demonstrates the platform features for a salon

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_status() {
    echo -e "${BLUE}[DEMO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check if services are running
check_services() {
    print_status "Checking if services are running..."
    
    if ! curl -f http://localhost:8000/health >/dev/null 2>&1; then
        print_warning "Backend is not running. Starting services..."
        docker-compose up -d
        sleep 10
    fi
    
    if ! curl -f http://localhost:3000 >/dev/null 2>&1; then
        print_warning "Frontend is not running. Please start the services first."
        exit 1
    fi
    
    print_success "All services are running!"
}

# Show platform URLs
show_urls() {
    echo
    print_status "🌐 Platform Access URLs:"
    echo
    echo -e "  📊 Dashboard: ${GREEN}http://localhost:3000${NC}"
    echo -e "  🔧 API: ${GREEN}http://localhost:8000${NC}"
    echo -e "  📚 API Docs: ${GREEN}http://localhost:8000/docs${NC}"
    echo -e "  🔍 Health Check: ${GREEN}http://localhost:8000/health${NC}"
    echo
}

# Demo salon features
demo_features() {
    echo
    print_status "🏪 Salon Platform Features Demo:"
    echo
    
    echo "🎯 Lead Management:"
    echo "  • Customer lead capture form"
    echo "  • AI-powered lead qualification"
    echo "  • Lead scoring and prioritization"
    echo "  • Customer database management"
    echo
    
    echo "📅 Appointment Booking:"
    echo "  • Real-time availability checking"
    echo "  • Automated appointment scheduling"
    echo "  • Stylist assignment"
    echo "  • Service duration management"
    echo
    
    echo "📱 Notifications:"
    echo "  • Booking confirmations (email/SMS)"
    echo "  • Appointment reminders (24h, 2h)"
    echo "  • Follow-up surveys"
    echo "  • Special offers and promotions"
    echo
    
    echo "📊 Analytics Dashboard:"
    echo "  • Daily appointments overview"
    echo "  • Revenue tracking by service"
    echo "  • Stylist performance metrics"
    echo "  • Customer retention rates"
    echo
    
    echo "🏪 Salon-Specific Features:"
    echo "  • Service categories (hair, beauty, wellness)"
    echo "  • Stylist specialties and availability"
    echo "  • German localization (EUR, German holidays)"
    echo "  • GDPR compliance (DSGVO)"
    echo
}

# Show sample data
show_sample_data() {
    echo
    print_status "📊 Sample Salon Data:"
    echo
    
    echo "💇‍♀️ Services Available:"
    echo "  • Women's Haircut - €35 (45 min)"
    echo "  • Men's Haircut - €25 (30 min)"
    echo "  • Hair Coloring - €80 (90 min)"
    echo "  • Highlights - €100 (120 min)"
    echo "  • Manicure - €25 (45 min)"
    echo "  • Facial - €45 (60 min)"
    echo
    
    echo "👩‍💼 Stylists:"
    echo "  • Anna Müller - Haircuts & Coloring"
    echo "  • Lisa Schmidt - Treatments & Styling"
    echo "  • Maria Weber - Nails & Facials"
    echo
    
    echo "🕒 Working Hours:"
    echo "  • Monday-Friday: 9:00 AM - 7:00 PM"
    echo "  • Saturday: 9:00 AM - 5:00 PM"
    echo "  • Sunday: Closed"
    echo
}

# Test API endpoints
test_api() {
    echo
    print_status "🔧 Testing API Endpoints:"
    echo
    
    # Test health endpoint
    if curl -f http://localhost:8000/health >/dev/null 2>&1; then
        print_success "✅ Health check: PASSED"
    else
        print_warning "❌ Health check: FAILED"
    fi
    
    # Test API documentation
    if curl -f http://localhost:8000/docs >/dev/null 2>&1; then
        print_success "✅ API documentation: AVAILABLE"
    else
        print_warning "❌ API documentation: NOT AVAILABLE"
    fi
    
    echo
}

# Show login instructions
show_login() {
    echo
    print_status "🔐 Login Instructions:"
    echo
    
    echo "Default Admin Credentials:"
    echo -e "  📧 Email: ${YELLOW}admin@beautyhavensalon.de${NC}"
    echo -e "  🔑 Password: ${YELLOW}admin123${NC}"
    echo
    
    print_warning "Important: Change the default password after first login!"
    echo
}

# Show next steps
show_next_steps() {
    echo
    print_status "📋 Next Steps:"
    echo
    
    echo "1. 🎨 Customize Your Salon:"
    echo "   • Update salon information"
    echo "   • Add your services and pricing"
    echo "   • Configure working hours"
    echo
    
    echo "2. 👥 Add Your Staff:"
    echo "   • Create stylist accounts"
    echo "   • Set up permissions"
    echo "   • Configure specialties"
    echo
    
    echo "3. 📝 Configure Lead Forms:"
    echo "   • Customize customer intake form"
    echo "   • Set up service categories"
    echo "   • Configure qualification criteria"
    echo
    
    echo "4. 📧 Set Up Notifications:"
    echo "   • Configure email settings"
    echo "   • Set up SMS (optional)"
    echo "   • Test notification templates"
    echo
    
    echo "5. 🧪 Test the Workflow:"
    echo "   • Create test leads"
    echo "   • Book test appointments"
    echo "   • Verify notifications"
    echo
}

# Show useful commands
show_commands() {
    echo
    print_status "🔧 Useful Commands:"
    echo
    
    echo "View Logs:"
    echo -e "  ${GREEN}docker-compose logs -f${NC}          # All services"
    echo -e "  ${GREEN}docker-compose logs -f backend${NC}  # Backend only"
    echo -e "  ${GREEN}docker-compose logs -f frontend${NC} # Frontend only"
    echo
    
    echo "Manage Services:"
    echo -e "  ${GREEN}docker-compose restart${NC}          # Restart all"
    echo -e "  ${GREEN}docker-compose down${NC}             # Stop all"
    echo -e "  ${GREEN}docker-compose up -d${NC}            # Start all"
    echo
    
    echo "Database:"
    echo -e "  ${GREEN}docker-compose exec postgres psql -U salon_user -d salon_db${NC}"
    echo
    
    echo "Backend Shell:"
    echo -e "  ${GREEN}docker-compose exec backend python${NC}"
    echo
}

# Main demo function
main() {
    echo -e "${GREEN}"
    cat << "EOF"
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║    🏪 Salon Lead Management Platform Demo                   ║
║                                                              ║
║    AI-Powered Lead Management & Automation for Salons       ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
EOF
    echo -e "${NC}"
    
    check_services
    show_urls
    demo_features
    show_sample_data
    test_api
    show_login
    show_next_steps
    show_commands
    
    echo
    print_success "🎉 Your salon platform is ready to use!"
    echo
    print_status "Open http://localhost:3000 in your browser to get started!"
    echo
}

# Run the demo
main "$@"
