# 🚀 Quick Start Guide - Salon Lead Management Platform

This guide will get your salon's Lead Management Platform up and running in minutes!

## 📋 Prerequisites

Before you start, make sure you have:

- **Docker** installed ([Download Docker](https://docs.docker.com/get-docker/))
- **Docker Compose** installed ([Download Docker Compose](https://docs.docker.com/compose/install/))
- **Git** installed ([Download Git](https://git-scm.com/downloads))

## 🏪 Method 1: Automated Salon Setup (Recommended)

This is the easiest way to get started - it will configure everything specifically for your salon:

### Step 1: Clone the Repository
```bash
git clone <your-repository-url>
cd lead-management-platform
```

### Step 2: Run the Salon Setup Script
```bash
# Make the script executable
chmod +x setup-salon.sh

# Run the automated setup
./setup-salon.sh
```

The script will:
- ✅ Ask for your salon details (name, contact info, address)
- ✅ Configure stylists and services
- ✅ Set up working hours
- ✅ Configure notifications
- ✅ Build and start all services
- ✅ Initialize the database with your salon data

### Step 3: Access Your Platform
Once the setup is complete, you can access:

- **🌐 Frontend Dashboard**: http://localhost:3000
- **🔧 Backend API**: http://localhost:8000
- **📚 API Documentation**: http://localhost:8000/docs

### Step 4: Login
Use the credentials provided by the setup script:
- **Email**: Your salon email address
- **Password**: `admin123`

**Important**: Change the password after first login!

## 🛠️ Method 2: Manual Setup

If you prefer to configure everything manually:

### Step 1: Clone and Setup
```bash
git clone <your-repository-url>
cd lead-management-platform
```

### Step 2: Configure Environment
```bash
# Copy the salon-specific environment template
cp salon.env.example .env

# Edit the configuration file
nano .env  # or use your preferred editor
```

### Step 3: Update Salon Settings
Edit the `.env` file with your salon information:

```bash
# Salon Business Details
BUSINESS_NAME="Your Salon Name"
BUSINESS_EMAIL="your@salon.com"
BUSINESS_PHONE="+49 30 12345678"
BUSINESS_WEBSITE="https://yoursalon.com"

# Salon Address
BUSINESS_ADDRESS_STREET="Your Street 123"
BUSINESS_ADDRESS_CITY="Berlin"
BUSINESS_ADDRESS_POSTAL_CODE="10115"
BUSINESS_ADDRESS_COUNTRY="Germany"

# Business Settings
BUSINESS_CURRENCY="EUR"
BUSINESS_LANGUAGE="de"
BUSINESS_TIMEZONE="Europe/Berlin"
```

### Step 4: Start Services
```bash
# Build and start all services
docker-compose up -d

# Check if services are running
docker-compose ps
```

### Step 5: Initialize Database
```bash
# Run database initialization
docker-compose exec backend python -c "
import asyncio
from app.core.database import init_db
from app.services.business_service import BusinessService
from app.services.user_service import UserService

async def init():
    await init_db()
    print('Database initialized!')

asyncio.run(init())
"
```

### Step 6: Create Admin User
```bash
# Create your admin account
docker-compose exec backend python -c "
import asyncio
from app.services.user_service import UserService

async def create_admin():
    user_service = UserService()
    admin_data = {
        'email': 'your@salon.com',
        'password': 'your-secure-password',
        'first_name': 'Admin',
        'last_name': 'Your Salon',
        'role': 'admin',
        'is_active': True
    }
    await user_service.create_user(admin_data)
    print('Admin user created!')

asyncio.run(create_admin())
"
```

## 🎯 What You'll Get

Once running, your salon will have:

### 📊 Dashboard Features
- **Lead Management**: Capture and qualify customer leads
- **Appointment Booking**: Automated scheduling system
- **Customer Database**: Track customer history and preferences
- **Analytics**: Revenue, appointments, and performance metrics
- **Staff Management**: Stylist schedules and performance

### 🤖 AI-Powered Features
- **Lead Qualification**: Automatically score and qualify leads
- **Smart Scheduling**: Optimize appointment slots
- **Customer Insights**: Predict customer behavior and preferences

### 📱 Communication
- **Email Notifications**: Booking confirmations and reminders
- **SMS Notifications**: Appointment reminders (optional)
- **Follow-up System**: Automated customer satisfaction surveys

### 🏪 Salon-Specific Features
- **Service Management**: Haircuts, treatments, beauty services
- **Stylist Assignment**: Match customers with appropriate stylists
- **Working Hours**: German business hours and holiday calendar
- **GDPR Compliance**: German data protection compliance

## 🔧 Useful Commands

### View Logs
```bash
# View all service logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Stop Services
```bash
# Stop all services
docker-compose down

# Stop and remove volumes (will delete data)
docker-compose down -v
```

### Restart Services
```bash
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart backend
```

### Update Services
```bash
# Pull latest changes and rebuild
git pull
docker-compose build
docker-compose up -d
```

## 🚨 Troubleshooting

### Services Won't Start
```bash
# Check if Docker is running
docker info

# Check available ports
netstat -tulpn | grep :3000
netstat -tulpn | grep :8000
```

### Database Connection Issues
```bash
# Check database status
docker-compose exec postgres pg_isready -U salon_user -d salon_db

# Reset database (WARNING: deletes all data)
docker-compose down -v
docker-compose up -d
```

### Frontend Not Loading
```bash
# Check frontend logs
docker-compose logs frontend

# Rebuild frontend
docker-compose build frontend
docker-compose up -d frontend
```

### Backend API Issues
```bash
# Check backend logs
docker-compose logs backend

# Test API health
curl http://localhost:8000/health

# Check API documentation
open http://localhost:8000/docs
```

## 📞 Next Steps

After your platform is running:

1. **🎨 Customize Your Salon Profile**
   - Update salon information
   - Add your services and pricing
   - Configure working hours

2. **👥 Add Your Staff**
   - Create stylist accounts
   - Set up permissions
   - Configure specialties

3. **📝 Configure Lead Forms**
   - Customize the customer intake form
   - Set up service categories
   - Configure qualification criteria

4. **📧 Set Up Notifications**
   - Configure email settings
   - Set up SMS (optional)
   - Test notification templates

5. **🧪 Test the Workflow**
   - Create test leads
   - Book test appointments
   - Verify notifications

## 🎉 Success!

Your salon Lead Management Platform is now ready to:
- ✅ Capture customer leads automatically
- ✅ Qualify leads with AI
- ✅ Book appointments seamlessly
- ✅ Send automated reminders
- ✅ Track business performance
- ✅ Grow your salon business!

**Need help?** Check the documentation:
- 📖 [Full Documentation](README.md)
- 🏪 [Salon Setup Guide](SALON_SETUP.md)
- 🚀 [Deployment Guide](DEPLOYMENT.md)

---

**Happy growing your salon business! 🏪✨**
