/**
 * Geolocation functionality for Women's Safety App
 */

let map;
let marker;
let watchId;
let locationSharing = false;

// Initialize map
function initMap() {
    const mapElement = document.getElementById('map');
    
    if (!mapElement) return;
    
    // Default location (center of map if user's location not available)
    const defaultLocation = { lat: 40.7128, lng: -74.0060 }; // New York City
    
    // Create the map
    map = new google.maps.Map(mapElement, {
        center: defaultLocation,
        zoom: 15,
        styles: isDarkMode() ? darkMapStyle : lightMapStyle,
        streetViewControl: false,
        mapTypeControl: false
    });
    
    // Create marker for user location
    marker = new google.maps.Marker({
        position: defaultLocation,
        map: map,
        title: 'Your Location',
        icon: {
            path: google.maps.SymbolPath.CIRCLE,
            scale: 10,
            fillColor: '#ff4081',
            fillOpacity: 1,
            strokeColor: '#ffffff',
            strokeWeight: 2
        }
    });
    
    // Get user's location if available
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            position => {
                const userLocation = {
                    lat: position.coords.latitude,
                    lng: position.coords.longitude
                };
                
                // Update map and marker
                map.setCenter(userLocation);
                marker.setPosition(userLocation);
                
                // Check if location sharing is enabled
                const locationToggle = document.getElementById('location-sharing');
                if (locationToggle && locationToggle.checked) {
                    startLocationSharing();
                }
            },
            error => {
                console.error('Error getting user location:', error);
                showAlert('Unable to get your location. Please check your browser permissions.', 'warning');
            }
        );
    } else {
        showAlert('Geolocation is not supported by your browser.', 'warning');
    }
    
    // Add event listener to location sharing toggle
    const locationToggle = document.getElementById('location-sharing');
    if (locationToggle) {
        locationToggle.addEventListener('change', function() {
            if (this.checked) {
                startLocationSharing();
            } else {
                stopLocationSharing();
            }
        });
    }
}

// Start location sharing
function startLocationSharing() {
    if (locationSharing) return;
    
    locationSharing = true;
    
    // Watch user's location
    if (navigator.geolocation) {
        watchId = navigator.geolocation.watchPosition(
            position => {
                const userLocation = {
                    lat: position.coords.latitude,
                    lng: position.coords.longitude
                };
                
                // Update map and marker
                map.setCenter(userLocation);
                marker.setPosition(userLocation);
                
                // Send location to server
                sendLocationToServer(userLocation.lat, userLocation.lng);
            },
            error => {
                console.error('Error watching user location:', error);
                showAlert('Unable to track your location. Please check your browser permissions.', 'warning');
                stopLocationSharing();
            },
            {
                enableHighAccuracy: true,
                maximumAge: 10000,
                timeout: 10000
            }
        );
    }
}

// Stop location sharing
function stopLocationSharing() {
    if (!locationSharing) return;
    
    locationSharing = false;
    
    // Stop watching user's location
    if (watchId) {
        navigator.geolocation.clearWatch(watchId);
        watchId = null;
    }
}

// Send location to server
function sendLocationToServer(latitude, longitude) {
    fetch('/location', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        },
        body: JSON.stringify({ latitude, longitude })
    })
    .then(response => response.json())
    .then(data => {
        console.log('Location updated:', data);
    })
    .catch(error => {
        console.error('Error updating location:', error);
    });
}

// Get CSRF token from meta tag
function getCSRFToken() {
    return document.querySelector('meta[name="csrf-token"]').getAttribute('content');
}

// Check if dark mode is enabled
function isDarkMode() {
    return document.body.classList.contains('dark-theme');
}

// Map styles for dark mode
const darkMapStyle = [
    { elementType: 'geometry', stylers: [{ color: '#242f3e' }] },
    { elementType: 'labels.text.stroke', stylers: [{ color: '#242f3e' }] },
    { elementType: 'labels.text.fill', stylers: [{ color: '#746855' }] },
    {
        featureType: 'administrative.locality',
        elementType: 'labels.text.fill',
        stylers: [{ color: '#d59563' }]
    },
    {
        featureType: 'poi',
        elementType: 'labels.text.fill',
        stylers: [{ color: '#d59563' }]
    },
    {
        featureType: 'poi.park',
        elementType: 'geometry',
        stylers: [{ color: '#263c3f' }]
    },
    {
        featureType: 'poi.park',
        elementType: 'labels.text.fill',
        stylers: [{ color: '#6b9a76' }]
    },
    {
        featureType: 'road',
        elementType: 'geometry',
        stylers: [{ color: '#38414e' }]
    },
    {
        featureType: 'road',
        elementType: 'geometry.stroke',
        stylers: [{ color: '#212a37' }]
    },
    {
        featureType: 'road',
        elementType: 'labels.text.fill',
        stylers: [{ color: '#9ca5b3' }]
    },
    {
        featureType: 'road.highway',
        elementType: 'geometry',
        stylers: [{ color: '#746855' }]
    },
    {
        featureType: 'road.highway',
        elementType: 'geometry.stroke',
        stylers: [{ color: '#1f2835' }]
    },
    {
        featureType: 'road.highway',
        elementType: 'labels.text.fill',
        stylers: [{ color: '#f3d19c' }]
    },
    {
        featureType: 'transit',
        elementType: 'geometry',
        stylers: [{ color: '#2f3948' }]
    },
    {
        featureType: 'transit.station',
        elementType: 'labels.text.fill',
        stylers: [{ color: '#d59563' }]
    },
    {
        featureType: 'water',
        elementType: 'geometry',
        stylers: [{ color: '#17263c' }]
    },
    {
        featureType: 'water',
        elementType: 'labels.text.fill',
        stylers: [{ color: '#515c6d' }]
    },
    {
        featureType: 'water',
        elementType: 'labels.text.stroke',
        stylers: [{ color: '#17263c' }]
    }
];

// Map styles for light mode
const lightMapStyle = [];

// Initialize map when page loads
document.addEventListener('DOMContentLoaded', function() {
    // Load Google Maps API dynamically
    if (document.getElementById('map')) {
        loadGoogleMapsAPI();
    }
});

// Load Google Maps API
function loadGoogleMapsAPI() {
    const script = document.createElement('script');
    script.src = `https://maps.googleapis.com/maps/api/js?key=${getGoogleMapsAPIKey()}&callback=initMap`;
    script.defer = true;
    script.async = true;
    document.head.appendChild(script);
}

// Get Google Maps API key (would come from environment variables in production)
function getGoogleMapsAPIKey() {
    // In a real app, this would be properly loaded from server-side
    // For this MVP, we're using a placeholder
    return 'YOUR_GOOGLE_MAPS_API_KEY';
}
