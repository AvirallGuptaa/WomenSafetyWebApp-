/**
 * SOS functionality for Women's Safety App
 */

let alarmSound;
let sosActive = false;

// Initialize SOS button
document.addEventListener('DOMContentLoaded', function() {
    const sosButton = document.getElementById('sos-button');
    
    if (sosButton) {
        // Initialize audio
        initAlarmSound();
        
        // Add event listener to SOS button
        sosButton.addEventListener('click', function() {
            if (confirm('Are you sure you want to send an SOS alert? This will notify your emergency contacts.')) {
                triggerSOS();
            }
        });
    }
});

// Initialize alarm sound
function initAlarmSound() {
    // Create audio context
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    const audioContext = new AudioContext();
    
    // Create oscillator for alarm sound
    alarmSound = {
        oscillator: null,
        gainNode: null,
        
        start: function() {
            this.oscillator = audioContext.createOscillator();
            this.gainNode = audioContext.createGain();
            
            // Configure oscillator
            this.oscillator.type = 'square';
            this.oscillator.frequency.setValueAtTime(800, audioContext.currentTime);
            
            // Connect nodes
            this.oscillator.connect(this.gainNode);
            this.gainNode.connect(audioContext.destination);
            
            // Start oscillator
            this.oscillator.start();
            
            // Create pulsing effect
            const now = audioContext.currentTime;
            this.gainNode.gain.setValueAtTime(1, now);
            this.gainNode.gain.setValueAtTime(0, now + 0.2);
            this.gainNode.gain.setValueAtTime(1, now + 0.4);
            this.gainNode.gain.setValueAtTime(0, now + 0.6);
            this.gainNode.gain.setValueAtTime(1, now + 0.8);
            
            // Schedule repeated pulses
            this.interval = setInterval(() => {
                const now = audioContext.currentTime;
                this.gainNode.gain.setValueAtTime(1, now);
                this.gainNode.gain.setValueAtTime(0, now + 0.2);
                this.gainNode.gain.setValueAtTime(1, now + 0.4);
                this.gainNode.gain.setValueAtTime(0, now + 0.6);
                this.gainNode.gain.setValueAtTime(1, now + 0.8);
            }, 1000);
        },
        
        stop: function() {
            if (this.oscillator) {
                this.oscillator.stop();
                this.oscillator = null;
            }
            
            if (this.interval) {
                clearInterval(this.interval);
                this.interval = null;
            }
        }
    };
}

// Trigger SOS
function triggerSOS() {
    if (sosActive) return;
    
    sosActive = true;
    
    // Play alarm sound
    if (alarmSound) {
        alarmSound.start();
    }
    
    // Get user's location
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            position => {
                const latitude = position.coords.latitude;
                const longitude = position.coords.longitude;
                
                // Send SOS alert to server
                sendSOSAlert(latitude, longitude);
            },
            error => {
                console.error('Error getting user location:', error);
                showAlert('Unable to get your location. Sending SOS without location data.', 'warning');
                
                // Send SOS alert without location
                sendSOSAlert(null, null);
            }
        );
    } else {
        showAlert('Geolocation is not supported by your browser. Sending SOS without location data.', 'warning');
        
        // Send SOS alert without location
        sendSOSAlert(null, null);
    }
    
    // Animate SOS button
    const sosButton = document.getElementById('sos-button');
    if (sosButton) {
        sosButton.classList.add('active');
        
        // Add cancel button
        const cancelButton = document.createElement('button');
        cancelButton.className = 'btn btn-warning position-fixed';
        cancelButton.style.bottom = '120px';
        cancelButton.style.right = '30px';
        cancelButton.style.zIndex = '1000';
        cancelButton.textContent = 'Cancel SOS';
        cancelButton.addEventListener('click', cancelSOS);
        document.body.appendChild(cancelButton);
    }
    
    // Show SOS active alert
    showAlert('SOS alert activated! Emergency contacts are being notified.', 'danger');
}

// Send SOS alert to server
function sendSOSAlert(latitude, longitude) {
    showSpinner();
    
    fetch('/sos', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        },
        body: JSON.stringify({ latitude, longitude })
    })
    .then(response => response.json())
    .then(data => {
        hideSpinner();
        
        if (data.status === 'success') {
            showAlert('Emergency alerts sent to your contacts!', 'success');
        } else {
            showAlert('Error sending emergency alerts. Please try again.', 'danger');
            cancelSOS();
        }
    })
    .catch(error => {
        hideSpinner();
        console.error('Error sending SOS alert:', error);
        showAlert('Error sending emergency alerts. Please try again.', 'danger');
        cancelSOS();
    });
}

// Cancel SOS
function cancelSOS() {
    if (!sosActive) return;
    
    sosActive = false;
    
    // Stop alarm sound
    if (alarmSound) {
        alarmSound.stop();
    }
    
    // Reset SOS button
    const sosButton = document.getElementById('sos-button');
    if (sosButton) {
        sosButton.classList.remove('active');
    }
    
    // Remove cancel button
    const cancelButton = document.querySelector('.btn-warning');
    if (cancelButton) {
        cancelButton.remove();
    }
    
    showAlert('SOS alert canceled.', 'info');
}

// Get CSRF token from meta tag
function getCSRFToken() {
    return document.querySelector('meta[name="csrf-token"]').getAttribute('content');
}
