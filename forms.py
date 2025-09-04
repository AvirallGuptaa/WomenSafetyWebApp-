from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, EmailField, TelField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError

class LoginForm(FlaskForm):
    """Login form"""
    email = EmailField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Log In')

class RegistrationForm(FlaskForm):
    """Registration form"""
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = EmailField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=8, message='Password must be at least 8 characters long')
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match')
    ])
    
    # Emergency Contact 1
    emergency_contact1_name = StringField('Emergency Contact 1 Name', validators=[DataRequired()])
    emergency_contact1_email = EmailField('Emergency Contact 1 Email', validators=[DataRequired(), Email()])
    emergency_contact1_phone = TelField('Emergency Contact 1 Phone', validators=[DataRequired()])
    
    # Emergency Contact 2
    emergency_contact2_name = StringField('Emergency Contact 2 Name', validators=[DataRequired()])
    emergency_contact2_email = EmailField('Emergency Contact 2 Email', validators=[DataRequired(), Email()])
    emergency_contact2_phone = TelField('Emergency Contact 2 Phone', validators=[DataRequired()])
    
    # Emergency Contact 3
    emergency_contact3_name = StringField('Emergency Contact 3 Name', validators=[DataRequired()])
    emergency_contact3_email = EmailField('Emergency Contact 3 Email', validators=[DataRequired(), Email()])
    emergency_contact3_phone = TelField('Emergency Contact 3 Phone', validators=[DataRequired()])
    
    submit = SubmitField('Register')

class EmergencyContactForm(FlaskForm):
    """Emergency contact form"""
    name = StringField('Contact Name', validators=[DataRequired()])
    email = EmailField('Contact Email', validators=[DataRequired(), Email()])
    phone = TelField('Contact Phone', validators=[DataRequired()])
    submit = SubmitField('Save Contact')

class ProfileForm(FlaskForm):
    """User profile form"""
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = EmailField('Email', validators=[DataRequired(), Email()])
    location_sharing = BooleanField('Enable Location Sharing')
    submit = SubmitField('Update Profile')
