import os
import logging
import json
import secrets
import base64
import numpy as np
import cv2
from datetime import datetime
from flask import Flask, render_template, flash, redirect, url_for, request, session, jsonify
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from utils import send_emergency_email, send_emergency_sms
from forms import LoginForm, RegistrationForm, EmergencyContactForm, ProfileForm
from models import User, EmergencyContact
from pymongo import MongoClient

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", secrets.token_hex(16))
csrf = CSRFProtect(app)
client=MongoClient(os.getenv("MONGO_URI"))
db=client['women_safety']
users=db['users']
# In-memory database
db = {
    'users': {},  # userid -> user_data
    'alerts': [],  # List of alert records
    'news': [],   # List of news articles
    'emotions': []  # List of emotion logs
}

# Load the trained emotion detection model and cascade classifier
try:
    # Set your machine model file path here. It's better to store this in a secure location.
    MODEL_PATH = 'C:\\Users\\Aviral Gupta\\OneDrive\\Desktop\\Women-Safety-main\\Women-Safety-main\\face_model.h5'
    model_best = load_model(MODEL_PATH)
    logger.info("Emotion detection model loaded successfully.")
except Exception as e:
    model_best = None
    logger.error(f"Error loading emotion detection model: {str(e)}")

# Load the pre-trained face cascade
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
class_names = ['Angry', 'Disgusted', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral']

# Routes
@app.route('/')
def index():
    """Home page route"""
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration route"""
    form = RegistrationForm()
    
    if form.validate_on_submit():
        # Check if email already exists
        for user in db['users'].values():
            if user['email'] == form.email.data:
                flash('Email already registered. Please use a different email.', 'danger')
                return render_template('register.html', form=form)
        
        # Generate a unique user ID
        user_id = len(db['users']) + 1
        
        # Create new user
        new_user = {
            'id': user_id,
            'name': form.name.data,
            'email': form.email.data,
            'password': generate_password_hash(form.password.data),
            'emergency_contacts': [
                {
                    'id': 1,
                    'name': form.emergency_contact1_name.data,
                    'email': form.emergency_contact1_email.data,
                    'phone': form.emergency_contact1_phone.data
                },
                {
                    'id': 2,
                    'name': form.emergency_contact2_name.data,
                    'email': form.emergency_contact2_email.data,
                    'phone': form.emergency_contact2_phone.data
                },
                {
                    'id': 3,
                    'name': form.emergency_contact3_name.data,
                    'email': form.emergency_contact3_email.data,
                    'phone': form.emergency_contact3_phone.data
                }
            ],
            'location_sharing': False
        }
        
        # Store user in database
        db['users'][user_id] = new_user
        users.insert_one(new_user)
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login route"""
    form = LoginForm()
    
    if form.validate_on_submit():
        # Check credentials
        for user_id, user in db['users'].items():
            if user['email'] == form.email.data and check_password_hash(user['password'], form.password.data):
                # Login successful, store user ID in session
                session['user_id'] = user_id
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard'))
        
        # If we reach here, login failed
        flash('Invalid email or password.', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/logout')
def logout():
    """User logout route"""
    session.pop('user_id', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    """User dashboard route"""
    if 'user_id' not in session:
        flash('Please log in to access the dashboard.', 'warning')
        return redirect(url_for('login'))
    
    user = db['users'].get(session['user_id'])
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('logout'))
    
    return render_template('dashboard.html', user=user)

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    """User profile route"""
    if 'user_id' not in session:
        flash('Please log in to access your profile.', 'warning')
        return redirect(url_for('login'))
    
    user = db['users'].get(session['user_id'])
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('logout'))
    
    form = ProfileForm(obj=user)
    
    if form.validate_on_submit():
        # Update user profile
        user['name'] = form.name.data
        user['email'] = form.email.data
        user['location_sharing'] = form.location_sharing.data
        
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    
    return render_template('profile.html', user=user, form=form)

@app.route('/contacts/<int:contact_id>', methods=['GET', 'POST'])
def edit_contact(contact_id):
    """Edit emergency contact route"""
    if 'user_id' not in session:
        flash('Please log in to access this feature.', 'warning')
        return redirect(url_for('login'))
    
    user = db['users'].get(session['user_id'])
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('logout'))
    
    # Find the contact to edit
    contact = None
    for c in user['emergency_contacts']:
        if c['id'] == contact_id:
            contact = c
            break
    
    if not contact:
        flash('Contact not found.', 'danger')
        return redirect(url_for('profile'))
    
    form = EmergencyContactForm(obj=contact)
    
    if form.validate_on_submit():
        # Update contact
        contact['name'] = form.name.data
        contact['email'] = form.email.data
        contact['phone'] = form.phone.data
        
        flash('Emergency contact updated successfully!', 'success')
        return redirect(url_for('profile'))
    
    return render_template('contact_form.html', form=form, contact_id=contact_id)

@app.route('/contacts/add', methods=['GET', 'POST'])
def add_contact():
    """Add emergency contact route"""
    if 'user_id' not in session:
        flash('Please log in to access this feature.', 'warning')
        return redirect(url_for('login'))
    
    user = db['users'].get(session['user_id'])
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('logout'))
    
    form = EmergencyContactForm()
    
    if form.validate_on_submit():
        # Generate a new contact ID
        contact_id = max([c['id'] for c in user['emergency_contacts']], default=0) + 1
        
        # Create new contact
        new_contact = {
            'id': contact_id,
            'name': form.name.data,
            'email': form.email.data,
            'phone': form.phone.data
        }
        
        # Add contact to user's emergency contacts
        user['emergency_contacts'].append(new_contact)
        
        flash('Emergency contact added successfully!', 'success')
        return redirect(url_for('profile'))
    
    return render_template('contact_form.html', form=form)

@app.route('/contacts/delete/<int:contact_id>', methods=['POST'])
def delete_contact(contact_id):
    """Delete emergency contact route"""
    if 'user_id' not in session:
        flash('Please log in to access this feature.', 'warning')
        return redirect(url_for('login'))
    
    user = db['users'].get(session['user_id'])
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('logout'))
    
    # Remove contact
    user['emergency_contacts'] = [c for c in user['emergency_contacts'] if c['id'] != contact_id]
    
    flash('Emergency contact deleted successfully!', 'success')
    return redirect(url_for('profile'))

@app.route('/sos', methods=['POST'])
def sos_alert():
    """SOS alert route"""
    if 'user_id' not in session:
        return jsonify({'status': 'error', 'message': 'Not logged in'}), 401
    
    user = db['users'].get(session['user_id'])
    if not user:
        return jsonify({'status': 'error', 'message': 'User not found'}), 404
    
    # Get location from request
    data = request.get_json()
    latitude = data.get('latitude')
    longitude = data.get('longitude')
    
    if not latitude or not longitude:
        return jsonify({'status': 'error', 'message': 'Location data missing'}), 400
    
    # Record the alert
    alert = {
        'user_id': session['user_id'],
        'timestamp': datetime.now().isoformat(),
        'location': {'latitude': latitude, 'longitude': longitude}
    }
    db['alerts'].append(alert)
    
    # Send emergency notifications
    for contact in user['emergency_contacts']:
        try:
            # Send email alert
            send_emergency_email(
                user['name'],
                contact['email'],
                latitude,
                longitude
            )
            print('======================================================================',contact['phone'])
            # Send SMS alert
            send_emergency_sms(
                user['name'],
                contact['phone'],
                latitude,
                longitude
            )
        except Exception as e:
            logger.error(f"Failed to send alert to {contact['email']}: {str(e)}")
    
    return jsonify({'status': 'success', 'message': 'Emergency alerts sent'})

@app.route('/location', methods=['POST'])
def update_location():
    """Update user location route"""
    if 'user_id' not in session:
        return jsonify({'status': 'error', 'message': 'Not logged in'}), 401
    
    user = db['users'].get(session['user_id'])
    if not user:
        return jsonify({'status': 'error', 'message': 'User not found'}), 404
    
    # Only process if location sharing is enabled
    if not user.get('location_sharing', False):
        return jsonify({'status': 'error', 'message': 'Location sharing disabled'}), 403
    
    # Get location from request
    data = request.get_json()
    latitude = data.get('latitude')
    longitude = data.get('longitude')
    
    if not latitude or not longitude:
        return jsonify({'status': 'error', 'message': 'Location data missing'}), 400
    
    # Update user's last known location
    user['last_location'] = {
        'latitude': latitude,
        'longitude': longitude,
        'timestamp': datetime.now().isoformat()
    }
    
    return jsonify({'status': 'success', 'message': 'Location updated'})

@app.route('/emotion', methods=['GET'])
def emotion_detection():
    """Emotion detection page route"""
    if 'user_id' not in session:
        flash('Please log in to access this feature.', 'warning')
        return redirect(url_for('login'))
    
    user = db['users'].get(session['user_id'])
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('logout'))
    
    return render_template('emotion.html', user=user)

@app.route('/emotion/detect', methods=['POST'])
def detect_emotion():
    """Detect emotion from image data and return result"""
    if not model_best:
        return jsonify({'status': 'error', 'message': 'Emotion model not loaded.'}), 500
    
    data = request.get_json()
    imageData = data.get('image')
    if not imageData:
        return jsonify({'status': 'error', 'message': 'Image data missing.'}), 400
    
    # Decode the base64 image data
    try:
        encoded_data = imageData.split(',')[1]
        nparr = np.frombuffer(base64.b64decode(encoded_data), np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Convert frame to grayscale for face detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces in the frame
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5, minSize=(30, 30))
        
        if len(faces) > 0:
            # Process the first detected face
            (x, y, w, h) = faces[0]
            face_roi = gray[y:y + h, x:x + w]
            
            # Resize and preprocess the face for the model
            face_image = cv2.resize(face_roi, (48, 48))
            face_image = image.img_to_array(face_image)
            face_image = np.expand_dims(face_image, axis=0)
            print('---------------------------------------------')
            # Predict emotion
            predictions = model_best.predict(face_image)
            emotion_label = class_names[np.argmax(predictions)]
            confidence_score = np.max(predictions)
            print('------------------------------',emotion_label)
            if(emotion_label==' Sad'):
                sos_alert()
            
            return jsonify({
                'status': 'success',
                'emotion': emotion_label,
                'confidence': float(confidence_score)
            })
        else:
            return jsonify({
                'status': 'success',
                'emotion': 'neutral', # Return neutral if no face is detected
                'confidence': 0.0
            })
            
    except Exception as e:
        logger.error(f"Error processing image for emotion detection: {str(e)}")
        return jsonify({'status': 'error', 'message': 'Failed to process image.'}), 500


@app.route('/emotion/log', methods=['POST'])
def log_emotion():
    """Log detected emotion route"""
    if 'user_id' not in session:
        return jsonify({'status': 'error', 'message': 'Not logged in'}), 401
    
    data = request.get_json()
    emotion = data.get('emotion')
    confidence = data.get('confidence')
    
    if not emotion:
        return jsonify({'status': 'error', 'message': 'Emotion data missing'}), 400
    
    # Log the emotion
    emotion_log = {
        'user_id': session['user_id'],
        'emotion': emotion,
        'confidence': confidence,
        'timestamp': datetime.now().isoformat()
    }
    db['emotions'].append(emotion_log)
    
    # Check if a negative emotion was detected
    negative_emotions = ['fear', 'angry', 'sad']
    needs_alert = emotion.lower() in negative_emotions and float(confidence) > 0.7
    
    return jsonify({
        'status': 'success',
        'message': 'Emotion logged',
        'alert_recommended': needs_alert
    })

@app.route('/news')
def news():
    """Women's safety news page route"""
    if 'user_id' not in session:
        flash('Please log in to access this feature.', 'warning')
        return redirect(url_for('login'))
    
    user = db['users'].get(session['user_id'])
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('logout'))
    
    # Get query parameters
    query = request.args.get('query', '')
    category = request.args.get('category', '')
    
    # Fetch news if not already in cache or search query provided
    if not db['news'] or query or category:
        try:
            # Use NewsAPI to fetch women's safety news
            # In a real app, we'd use the actual API key from env vars
            news_api_key = os.environ.get('NEWS_API_KEY', 'dummy_key')
            search_term = f"women safety {query}".strip()
            
            # For MVP, we'll use a simplified approach
            # In a real app, we'd make an an actual API call
            sample_news = [
                {
                    'title': 'A new app designed for women safety',
                    'description': 'A new app designed to improve women\'s safety has been launched nationwide.',
                    'url': 'https://sleepyclasses.com/womens-safety-in-india/',
                    'urlToImage': 'https://res.cloudinary.com/dww37x72g/image/upload/v1763057387/w3_uxnlq1.jpg',
                    'publishedAt': '2023-05-15T09:30:00Z',
                    'category': 'technology'
                },
                {
                    'title': 'Government Announces New Safety Measures for Women',
                    'description': 'The government has announced new measures to enhance women\'s safety in public places.',
                    'url': 'https://www.mha.gov.in/en/divisionofmha/women-safety-division',
                    'urlToImage': 'https://res.cloudinary.com/dww37x72g/image/upload/v1763057249/w2_gcz3ri.jpg',
                    'publishedAt': '2023-05-14T12:45:00Z',
                    'category': 'policy'
                },
                {
                    'title': 'Self-Defense Workshop for Women',
                    'description': 'A series of self-defense workshops for women is being organized across the city.',
                    'url': 'https://invictus.in/self-defence-training/',
                    'urlToImage': 'https://res.cloudinary.com/dww37x72g/image/upload/v1763057164/w1_hwpfhy.jpg',
                    'publishedAt': '2023-05-13T15:20:00Z',
                    'category': 'events'
                }
            ]
            
            # Filter news based on search query and category
            filtered_news = sample_news
            if query:
                filtered_news = [n for n in filtered_news if query.lower() in n['title'].lower() or query.lower() in n['description'].lower()]
            if category:
                filtered_news = [n for n in filtered_news if n['category'] == category]
            
            db['news'] = filtered_news
            
        except Exception as e:
            logger.error(f"Failed to fetch news: {str(e)}")
            db['news'] = []
    
    return render_template('news.html', news=db['news'], query=query, category=category)

@app.route('/toggle-theme', methods=['POST'])
def toggle_theme():
    """Toggle dark/light theme route"""
    theme = request.json.get('theme')
    if theme in ['dark', 'light']:
        session['theme'] = theme
        return jsonify({'status': 'success', 'theme': theme})
    return jsonify({'status': 'error', 'message': 'Invalid theme'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)