import joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import re
from typing import Dict, List, Tuple, Optional
import structlog

logger = structlog.get_logger()


class LeadScorer:
    """AI-powered lead scoring system"""
    
    def __init__(self, model_path: str = "app/ml/models/lead_scoring_model.pkl"):
        self.model_path = model_path
        self.model = None
        self.vectorizer = None
        self.scaler = None
        self.label_encoders = {}
        self.feature_names = []
        self.threshold = 0.7
        
        # Load or initialize model
        self._load_model()
    
    def _load_model(self):
        """Load trained model or initialize new one"""
        try:
            model_data = joblib.load(self.model_path)
            self.model = model_data['model']
            self.vectorizer = model_data['vectorizer']
            self.scaler = model_data['scaler']
            self.label_encoders = model_data['label_encoders']
            self.feature_names = model_data['feature_names']
            self.threshold = model_data.get('threshold', 0.7)
            logger.info("Loaded trained lead scoring model")
        except FileNotFoundError:
            logger.info("No trained model found, initializing new model")
            self._initialize_model()
    
    def _initialize_model(self):
        """Initialize new model components"""
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.scaler = StandardScaler()
        self.label_encoders = {}
    
    def _extract_features(self, lead_data: Dict) -> pd.DataFrame:
        """Extract and engineer features from lead data"""
        features = {}
        
        # Text features
        text_features = self._extract_text_features(lead_data)
        features.update(text_features)
        
        # Categorical features
        categorical_features = self._extract_categorical_features(lead_data)
        features.update(categorical_features)
        
        # Numerical features
        numerical_features = self._extract_numerical_features(lead_data)
        features.update(numerical_features)
        
        # Behavioral features
        behavioral_features = self._extract_behavioral_features(lead_data)
        features.update(behavioral_features)
        
        return pd.DataFrame([features])
    
    def _extract_text_features(self, lead_data: Dict) -> Dict:
        """Extract features from text fields"""
        features = {}
        
        # Combine text fields for analysis
        text_fields = [
            lead_data.get('service_requested', ''),
            lead_data.get('description', ''),
            lead_data.get('company', ''),
            lead_data.get('job_title', '')
        ]
        combined_text = ' '.join(filter(None, text_fields))
        
        # Text length features
        features['text_length'] = len(combined_text)
        features['word_count'] = len(combined_text.split())
        features['avg_word_length'] = np.mean([len(word) for word in combined_text.split()]) if combined_text.split() else 0
        
        # Service keywords (high-value services)
        high_value_keywords = [
            'consultation', 'consulting', 'strategy', 'planning', 'analysis',
            'implementation', 'development', 'design', 'premium', 'exclusive',
            'urgent', 'asap', 'immediate', 'priority'
        ]
        
        features['high_value_keywords'] = sum(
            1 for keyword in high_value_keywords 
            if keyword.lower() in combined_text.lower()
        )
        
        # Urgency indicators
        urgency_keywords = ['urgent', 'asap', 'immediate', 'quick', 'fast', 'emergency']
        features['urgency_score'] = sum(
            1 for keyword in urgency_keywords 
            if keyword.lower() in combined_text.lower()
        )
        
        return features
    
    def _extract_categorical_features(self, lead_data: Dict) -> Dict:
        """Extract and encode categorical features"""
        features = {}
        
        # Source encoding
        source = lead_data.get('source', 'website')
        if 'source' not in self.label_encoders:
            self.label_encoders['source'] = LabelEncoder()
            # Initialize with common sources
            self.label_encoders['source'].fit(['website', 'phone', 'email', 'social_media', 'referral', 'walk_in', 'other'])
        
        try:
            features['source_encoded'] = self.label_encoders['source'].transform([source])[0]
        except ValueError:
            features['source_encoded'] = self.label_encoders['source'].transform(['other'])[0]
        
        # Company size estimation
        company = lead_data.get('company', '')
        if company:
            if any(word in company.lower() for word in ['gmbh', 'ag', 'inc', 'corp', 'ltd']):
                features['company_size'] = 2  # Medium/Large
            elif any(word in company.lower() for word in ['startup', 'small', 'local']):
                features['company_size'] = 0  # Small
            else:
                features['company_size'] = 1  # Unknown/Medium
        else:
            features['company_size'] = 0  # No company = individual
        
        return features
    
    def _extract_numerical_features(self, lead_data: Dict) -> Dict:
        """Extract numerical features"""
        features = {}
        
        # Budget features
        budget = lead_data.get('budget', 0)
        features['budget'] = budget if budget else 0
        features['has_budget'] = 1 if budget and budget > 0 else 0
        
        # Contact completeness
        contact_fields = ['email', 'phone', 'first_name', 'last_name']
        features['contact_completeness'] = sum(
            1 for field in contact_fields 
            if lead_data.get(field)
        ) / len(contact_fields)
        
        return features
    
    def _extract_behavioral_features(self, lead_data: Dict) -> Dict:
        """Extract behavioral features"""
        features = {}
        
        # Time-based features (if available)
        created_at = lead_data.get('created_at')
        if created_at:
            from datetime import datetime
            if isinstance(created_at, str):
                created_at = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
            
            # Hour of day
            features['hour_of_day'] = created_at.hour
            
            # Day of week (0=Monday, 6=Sunday)
            features['day_of_week'] = created_at.weekday()
            
            # Is business hours
            features['is_business_hours'] = 1 if 9 <= created_at.hour <= 17 else 0
        else:
            features['hour_of_day'] = 12  # Default to noon
            features['day_of_week'] = 0   # Default to Monday
            features['is_business_hours'] = 1
        
        return features
    
    def score_lead(self, lead_data: Dict) -> Dict:
        """Score a lead and return qualification details"""
        try:
            # Extract features
            features_df = self._extract_features(lead_data)
            
            if self.model is None:
                # Return default scoring if model not trained
                return {
                    'score': 0.5,
                    'confidence': 0.0,
                    'is_qualified': False,
                    'reason': 'Model not trained yet',
                    'features': features_df.to_dict('records')[0]
                }
            
            # Transform features
            X = self._transform_features(features_df)
            
            # Get prediction probabilities
            probabilities = self.model.predict_proba(X)[0]
            score = probabilities[1] if len(probabilities) > 1 else 0.5
            
            # Determine qualification
            is_qualified = score >= self.threshold
            
            # Generate reason
            reason = self._generate_qualification_reason(lead_data, features_df, score)
            
            return {
                'score': float(score),
                'confidence': float(max(probabilities)),
                'is_qualified': is_qualified,
                'reason': reason,
                'features': features_df.to_dict('records')[0]
            }
            
        except Exception as e:
            logger.error("Error scoring lead", error=str(e))
            return {
                'score': 0.0,
                'confidence': 0.0,
                'is_qualified': False,
                'reason': f'Error during scoring: {str(e)}',
                'features': {}
            }
    
    def _transform_features(self, features_df: pd.DataFrame) -> np.ndarray:
        """Transform features for model prediction"""
        # Handle text features
        text_features = features_df[['text_length', 'word_count', 'avg_word_length', 'high_value_keywords', 'urgency_score']].values
        
        # Handle categorical features
        categorical_features = features_df[['source_encoded', 'company_size']].values
        
        # Handle numerical features
        numerical_features = features_df[['budget', 'has_budget', 'contact_completeness']].values
        
        # Handle behavioral features
        behavioral_features = features_df[['hour_of_day', 'day_of_week', 'is_business_hours']].values
        
        # Combine all features
        X = np.hstack([
            text_features,
            categorical_features,
            numerical_features,
            behavioral_features
        ])
        
        # Scale features if scaler is fitted
        if self.scaler and hasattr(self.scaler, 'mean_'):
            X = self.scaler.transform(X)
        
        return X
    
    def _generate_qualification_reason(self, lead_data: Dict, features: pd.DataFrame, score: float) -> str:
        """Generate human-readable qualification reason"""
        reasons = []
        
        # Budget analysis
        budget = lead_data.get('budget', 0)
        if budget and budget > 1000:
            reasons.append("High budget indicated")
        elif budget and budget > 0:
            reasons.append("Budget specified")
        
        # Urgency analysis
        urgency_score = features.iloc[0]['urgency_score']
        if urgency_score > 0:
            reasons.append("Urgency indicators present")
        
        # Contact completeness
        contact_completeness = features.iloc[0]['contact_completeness']
        if contact_completeness >= 0.75:
            reasons.append("Complete contact information")
        
        # Source analysis
        source = lead_data.get('source', 'website')
        if source in ['referral', 'phone']:
            reasons.append("High-quality lead source")
        
        # Service analysis
        service = lead_data.get('service_requested', '').lower()
        if any(keyword in service for keyword in ['consultation', 'strategy', 'planning']):
            reasons.append("High-value service requested")
        
        if not reasons:
            reasons.append("Standard lead profile")
        
        return "; ".join(reasons)
    
    def train_model(self, training_data: List[Dict], labels: List[int]) -> Dict:
        """Train the lead scoring model"""
        try:
            logger.info("Starting model training", data_points=len(training_data))
            
            # Extract features for all training data
            features_list = []
            for lead_data in training_data:
                features_df = self._extract_features(lead_data)
                features_list.append(features_df)
            
            # Combine features
            X = pd.concat(features_list, ignore_index=True)
            y = np.array(labels)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Transform features
            X_train_transformed = self._transform_features(X_train)
            X_test_transformed = self._transform_features(X_test)
            
            # Train model
            self.model.fit(X_train_transformed, y_train)
            
            # Evaluate model
            y_pred = self.model.predict(X_test_transformed)
            accuracy = accuracy_score(y_test, y_pred)
            
            # Save model
            self._save_model()
            
            logger.info("Model training completed", accuracy=accuracy)
            
            return {
                'accuracy': accuracy,
                'classification_report': classification_report(y_test, y_pred),
                'feature_importance': dict(zip(X.columns, self.model.feature_importances_))
            }
            
        except Exception as e:
            logger.error("Error training model", error=str(e))
            raise
    
    def _save_model(self):
        """Save trained model to disk"""
        model_data = {
            'model': self.model,
            'vectorizer': self.vectorizer,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_names': self.feature_names,
            'threshold': self.threshold
        }
        
        # Ensure directory exists
        import os
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        
        joblib.dump(model_data, self.model_path)
        logger.info("Model saved", path=self.model_path)
    
    def update_threshold(self, new_threshold: float):
        """Update qualification threshold"""
        self.threshold = new_threshold
        self._save_model()
        logger.info("Threshold updated", new_threshold=new_threshold)
