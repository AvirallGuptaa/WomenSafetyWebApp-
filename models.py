"""
Models for the Women's Safety App

Note: In this MVP, we're using in-memory storage instead of a database,
but we define these models for reference and type hinting.
"""

class User:
    """User model"""
    def __init__(self, id, name, email, password_hash):
        self.id = id
        self.name = name
        self.email = email
        self.password_hash = password_hash
        self.emergency_contacts = []
        self.location_sharing = False
        self.last_location = None

class EmergencyContact:
    """Emergency contact model"""
    def __init__(self, id, name, email, phone, user_id):
        self.id = id
        self.name = name
        self.email = email
        self.phone = phone
        self.user_id = user_id

class AlertLog:
    """Alert log model"""
    def __init__(self, user_id, timestamp, location):
        self.user_id = user_id
        self.timestamp = timestamp
        self.location = location

class NewsArticle:
    """News article model"""
    def __init__(self, title, description, url, image_url, published_at, category):
        self.title = title
        self.description = description
        self.url = url
        self.image_url = image_url
        self.published_at = published_at
        self.category = category

class EmotionLog:
    """Emotion log model"""
    def __init__(self, user_id, emotion, confidence, timestamp):
        self.user_id = user_id
        self.emotion = emotion
        self.confidence = confidence
        self.timestamp = timestamp
