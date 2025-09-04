/**
 * Emotion detection functionality for Women's Safety App
 */

let video;
let canvas;
let context;
let emotionLabel;
let emotionInterval;
let stream;
let emotionData = {
    currentEmotion: 'neutral',
    confidence: 0,
    timestamp: Date.now(),
    negativeEmotionCount: 0
};

// Initialize emotion detection
function initEmotionDetection() {
    video = document.getElementById('video');
    canvas = document.getElementById('canvas');
    emotionLabel = document.getElementById('emotion-label');
    
    if (!video || !canvas || !emotionLabel) return;
    
    context = canvas.getContext('2d');
    
    // Request access to webcam
    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices.getUserMedia({ video: true })
            .then(function(currentStream) {
                stream = currentStream;
                video.srcObject = stream;
                video.play();
                
                // Once video is playing, start sending frames
                video.addEventListener('loadeddata', () => {
                    // Set canvas dimensions to match video
                    canvas.width = video.videoWidth;
                    canvas.height = video.videoHeight;
                    
                    // Start detecting emotions
                    startEmotionDetection();
                });
            })
            .catch(function(error) {
                console.error('Error accessing webcam:', error);
                showAlert('Unable to access your camera. Please check your browser permissions.', 'warning');
            });
    } else {
        showAlert('Your browser does not support accessing the camera.', 'warning');
    }
}

// Start emotion detection
function startEmotionDetection() {
    // Send frames for emotion detection at regular intervals
    emotionInterval = setInterval(sendFrameForDetection, 1000);
}

// Stop emotion detection
function stopEmotionDetection() {
    clearInterval(emotionInterval);
    
    // Stop webcam stream
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
    }
}

// Send video frame to server for emotion detection
function sendFrameForDetection() {
    if (!video || !context) return;
    
    // Draw current video frame to canvas
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    // Get image data from canvas
    const imageData = canvas.toDataURL('image/jpeg');
    
    // Send image data to the server
    fetch('/emotion/detect', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        },
        body: JSON.stringify({ image: imageData })
    })
    .then(response => response.json())
    .then(data => {
        if (data.emotion && data.confidence) {
            // Update emotion data with server's response
            emotionData.currentEmotion = data.emotion;
            emotionData.confidence = data.confidence;
            
            // Check if detected emotion is negative
            const negativeEmotions = ['sad', 'angry', 'fear'];
            if (negativeEmotions.includes(data.emotion.toLowerCase()) && data.confidence > 0.7) {
                emotionData.negativeEmotionCount++;
                
                // If multiple negative emotions detected, show alert
                if (emotionData.negativeEmotionCount >= 3) {
                    showEmotionAlert();
                    emotionData.negativeEmotionCount = 0; // Reset counter
                }
            } else {
                // Reduce negative emotion counter
                emotionData.negativeEmotionCount = Math.max(0, emotionData.negativeEmotionCount - 0.5);
            }
            
            // Update UI
            updateEmotionUI(data.emotion, data.confidence);
            
            // Log emotion to server
            logEmotionToServer(data.emotion, data.confidence);
        }
    })
    .catch(error => {
        console.error('Error detecting emotion:', error);
    });
}

// Update emotion UI
function updateEmotionUI(emotion, confidence) {
    // Set emotion label
    emotionLabel.textContent = `${emotion.toUpperCase()} (${Math.round(confidence * 100)}%)`;
    
    // Style based on emotion
    switch (emotion.toLowerCase()) {
        case 'happy':
            emotionLabel.style.backgroundColor = 'rgba(76, 175, 80, 0.8)'; // Green
            break;
        case 'sad':
            emotionLabel.style.backgroundColor = 'rgba(33, 150, 243, 0.8)'; // Blue
            break;
        case 'angry':
            emotionLabel.style.backgroundColor = 'rgba(244, 67, 54, 0.8)'; // Red
            break;
        case 'surprised':
            emotionLabel.style.backgroundColor = 'rgba(255, 152, 0, 0.8)'; // Orange
            break;
        case 'fear':
            emotionLabel.style.backgroundColor = 'rgba(156, 39, 176, 0.8)'; // Purple
            break;
        case 'neutral':
        default:
            emotionLabel.style.backgroundColor = 'rgba(158, 158, 158, 0.8)'; // Grey
    }
}

// Show emotion alert
function showEmotionAlert() {
    const alertContainer = document.getElementById('emotion-alert');
    if (alertContainer) {
        alertContainer.classList.remove('d-none');
        
        // Add event listener to SOS button in alert
        const sosButton = alertContainer.querySelector('.btn-danger');
        if (sosButton) {
            sosButton.addEventListener('click', triggerSOS);
        }
        
        // Add event listener to dismiss button
        const dismissButton = alertContainer.querySelector('.btn-secondary');
        if (dismissButton) {
            dismissButton.addEventListener('click', function() {
                alertContainer.classList.add('d-none');
            });
        }
    }
}

// Log emotion to server
function logEmotionToServer(emotion, confidence) {
    fetch('/emotion/log', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        },
        body: JSON.stringify({ emotion, confidence })
    })
    .then(response => response.json())
    .then(data => {
        console.log('Emotion logged:', data);
        
        // If server recommends alert, show it
        if (data.alert_recommended) {
            showEmotionAlert();
        }
    })
    .catch(error => {
        console.error('Error logging emotion:', error);
    });
}

// Get CSRF token from meta tag
function getCSRFToken() {
    return document.querySelector('meta[name="csrf-token"]').getAttribute('content');
}

// Initialize emotion detection when page loads
document.addEventListener('DOMContentLoaded', function() {
    const emotionContainer = document.getElementById('emotion-container');
    if (emotionContainer) {
        initEmotionDetection();
        
        // Stop emotion detection when leaving page
        window.addEventListener('beforeunload', function() {
            stopEmotionDetection();
        });
    }
});