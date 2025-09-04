/**
 * Audio synthesis for alarm sound
 * Using Web Audio API to create a siren sound
 */

class AlarmSound {
    constructor() {
        // Create audio context
        this.AudioContext = window.AudioContext || window.webkitAudioContext;
        this.audioContext = new this.AudioContext();
        
        // Initialize properties
        this.oscillator = null;
        this.gainNode = null;
        this.isPlaying = false;
        this.interval = null;
    }
    
    // Start alarm sound
    start() {
        if (this.isPlaying) return;
        
        // Create oscillator and gain node
        this.oscillator = this.audioContext.createOscillator();
        this.gainNode = this.audioContext.createGain();
        
        // Configure oscillator
        this.oscillator.type = 'square';
        this.oscillator.frequency.setValueAtTime(800, this.audioContext.currentTime);
        
        // Connect nodes
        this.oscillator.connect(this.gainNode);
        this.gainNode.connect(this.audioContext.destination);
        
        // Start oscillator
        this.oscillator.start();
        this.isPlaying = true;
        
        // Create pulsing effect
        this._createPulse();
        this.interval = setInterval(() => this._createPulse(), 1000);
    }
    
    // Create pulsing effect
    _createPulse() {
        const now = this.audioContext.currentTime;
        this.gainNode.gain.setValueAtTime(1, now);
        this.gainNode.gain.setValueAtTime(0, now + 0.2);
        this.gainNode.gain.setValueAtTime(1, now + 0.4);
        this.gainNode.gain.setValueAtTime(0, now + 0.6);
        this.gainNode.gain.setValueAtTime(1, now + 0.8);
    }
    
    // Stop alarm sound
    stop() {
        if (!this.isPlaying) return;
        
        // Stop oscillator
        if (this.oscillator) {
            this.oscillator.stop();
            this.oscillator = null;
        }
        
        // Clear interval
        if (this.interval) {
            clearInterval(this.interval);
            this.interval = null;
        }
        
        this.isPlaying = false;
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = AlarmSound;
}
