# AI-Powered Lead Management & Automation Platform

A comprehensive solution for small businesses to automate customer lead management, qualification, and appointment booking with AI-driven insights.

## 🎯 Features

### Core Features
- **Lead Intake Portal**: Branded web forms for customer submissions
- **AI-Driven Lead Qualification**: ML-based scoring system
- **Automated Appointment Booking**: Smart scheduling with availability management
- **Notification System**: Email/SMS confirmations and reminders
- **Business Dashboard**: KPI tracking and analytics
- **GDPR Compliance**: Built-in data protection and consent management
- **Localization**: German/English language support

### Technical Features
- **Scalable Architecture**: Microservices with Docker containerization
- **Modern Tech Stack**: FastAPI, React, PostgreSQL, Redis
- **AI/ML Integration**: scikit-learn for lead scoring
- **Real-time Updates**: WebSocket connections for live dashboard
- **Security**: JWT authentication, data encryption
- **Monitoring**: Health checks and logging

## 🏗️ Architecture

```
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Configuration, security
│   │   ├── models/         # Database models
│   │   ├── services/       # Business logic
│   │   ├── ml/             # AI/ML components
│   │   └── utils/          # Utilities
│   ├── tests/              # Backend tests
│   └── requirements.txt    # Python dependencies
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   ├── hooks/          # Custom hooks
│   │   └── utils/          # Utilities
│   ├── public/             # Static assets
│   └── package.json        # Node dependencies
├── docker-compose.yml      # Development environment
├── Dockerfile.backend      # Backend container
├── Dockerfile.frontend     # Frontend container
└── .env.example           # Environment variables template
```

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.9+ (for local development)

### Development Setup

1. **Clone and setup environment**:
```bash
git clone <repository-url>
cd lead-management-platform
cp .env.example .env
# Edit .env with your configuration
```

2. **Start with Docker**:
```bash
docker-compose up -d
```

3. **Access the application**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Local Development

1. **Backend setup**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

2. **Frontend setup**:
```bash
cd frontend
npm install
npm start
```

## 📊 Dashboard Features

### Lead Management
- Real-time lead capture and display
- AI-powered lead scoring and qualification
- Lead status tracking and workflow management
- Customer profile management

### Appointment Booking
- Automated slot assignment
- Calendar integration
- Booking confirmation system
- Reminder notifications

### Analytics & KPIs
- Lead conversion rates
- Appointment booking trends
- Customer acquisition metrics
- Revenue forecasting

### GDPR Compliance
- Data consent management
- Right to be forgotten
- Data export functionality
- Privacy policy integration

## 🌍 Localization

The platform supports multiple languages:
- English (default)
- German (Deutsch)

Language switching is available in the user interface.

## 🔧 Configuration

Key environment variables:
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SECRET_KEY`: JWT secret key
- `SMTP_*`: Email configuration
- `SMS_*`: SMS provider configuration
- `AI_MODEL_PATH`: Path to trained ML model

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 📦 Deployment

### Production Deployment
```bash
# Build and deploy
docker-compose -f docker-compose.prod.yml up -d
```

### Cloud Deployment
- **Render**: Use the provided `render.yaml`
- **Heroku**: Use the provided `Procfile`
- **AWS**: Use the provided CloudFormation templates

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the documentation at `/docs`
- Contact: support@leadmanagement.com
