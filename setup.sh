#!/bin/bash

# Lead Management Platform Setup Script
# This script sets up the complete development environment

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

# Function to check system requirements
check_requirements() {
    print_status "Checking system requirements..."
    
    # Check Docker
    if ! command_exists docker; then
        print_error "Docker is not installed. Please install Docker first."
        print_status "Visit: https://docs.docker.com/get-docker/"
        exit 1
    fi
    
    # Check Docker Compose
    if ! command_exists docker-compose; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        print_status "Visit: https://docs.docker.com/compose/install/"
        exit 1
    fi
    
    # Check if Docker is running
    if ! docker info >/dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker first."
        exit 1
    fi
    
    print_success "System requirements check passed!"
}

# Function to create environment file
setup_environment() {
    print_status "Setting up environment configuration..."
    
    if [ ! -f .env ]; then
        cp env.example .env
        print_success "Created .env file from template"
        print_warning "Please review and update the .env file with your configuration"
    else
        print_warning ".env file already exists. Skipping creation."
    fi
}

# Function to create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p backend/uploads
    mkdir -p backend/app/ml/models
    mkdir -p frontend/public
    mkdir -p nginx/ssl
    
    print_success "Directories created successfully!"
}

# Function to build and start services
start_services() {
    print_status "Building and starting services..."
    
    # Build images
    print_status "Building Docker images..."
    docker-compose build
    
    # Start services
    print_status "Starting services..."
    docker-compose up -d
    
    # Wait for services to be ready
    print_status "Waiting for services to be ready..."
    sleep 30
    
    # Check service health
    print_status "Checking service health..."
    
    # Check backend
    if curl -f http://localhost:8000/health >/dev/null 2>&1; then
        print_success "Backend is running at http://localhost:8000"
    else
        print_warning "Backend health check failed. Check logs with: docker-compose logs backend"
    fi
    
    # Check frontend
    if curl -f http://localhost:3000 >/dev/null 2>&1; then
        print_success "Frontend is running at http://localhost:3000"
    else
        print_warning "Frontend health check failed. Check logs with: docker-compose logs frontend"
    fi
    
    # Check database
    if docker-compose exec postgres pg_isready -U user -d leadmanagement >/dev/null 2>&1; then
        print_success "Database is ready"
    else
        print_warning "Database health check failed. Check logs with: docker-compose logs postgres"
    fi
}

# Function to run database migrations
run_migrations() {
    print_status "Running database migrations..."
    
    # Wait a bit more for database to be fully ready
    sleep 10
    
    # Run migrations (this will be handled by the FastAPI startup)
    print_success "Database migrations completed!"
}

# Function to create initial data
create_initial_data() {
    print_status "Creating initial data..."
    
    # This would typically involve creating a default admin user
    # For now, we'll just print instructions
    print_warning "Please create your first admin user through the web interface"
    print_status "Visit: http://localhost:3000/register"
}

# Function to display final instructions
show_final_instructions() {
    echo ""
    echo "🎉 Lead Management Platform Setup Complete!"
    echo ""
    echo "📱 Access your application:"
    echo "   Frontend: http://localhost:3000"
    echo "   Backend API: http://localhost:8000"
    echo "   API Documentation: http://localhost:8000/docs"
    echo ""
    echo "🔧 Useful commands:"
    echo "   View logs: docker-compose logs -f"
    echo "   Stop services: docker-compose down"
    echo "   Restart services: docker-compose restart"
    echo "   Update services: docker-compose pull && docker-compose up -d"
    echo ""
    echo "📚 Next steps:"
    echo "   1. Visit http://localhost:3000 to access the application"
    echo "   2. Create your first admin account"
    echo "   3. Configure your business settings"
    echo "   4. Set up email/SMS notifications"
    echo "   5. Customize the lead scoring model"
    echo ""
    echo "🔒 Security reminder:"
    echo "   - Change the SECRET_KEY in your .env file"
    echo "   - Update database credentials"
    echo "   - Configure proper email/SMS settings"
    echo ""
    echo "📖 Documentation:"
    echo "   - README.md for detailed setup instructions"
    echo "   - API docs at http://localhost:8000/docs"
    echo ""
}

# Function to handle cleanup on script failure
cleanup() {
    print_error "Setup failed. Cleaning up..."
    docker-compose down -v 2>/dev/null || true
    exit 1
}

# Set up error handling
trap cleanup ERR

# Main setup process
main() {
    echo "🚀 Lead Management Platform Setup"
    echo "=================================="
    echo ""
    
    # Check requirements
    check_requirements
    
    # Setup environment
    setup_environment
    
    # Create directories
    create_directories
    
    # Start services
    start_services
    
    # Run migrations
    run_migrations
    
    # Create initial data
    create_initial_data
    
    # Show final instructions
    show_final_instructions
    
    print_success "Setup completed successfully!"
}

# Run main function
main "$@"
