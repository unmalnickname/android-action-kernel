#!/usr/bin/env python3
"""
Voice Input Module for Android Action Kernel
Provides speech-to-text capabilities for hands-free control.
"""

import speech_recognition as sr
import sys
import time


class VoiceInput:
    """
    Handles voice input using SpeechRecognition library.
    Uses Google's free STT API by default.
    """
    
    def __init__(self, energy_threshold=300, pause_threshold=0.8):
        """
        Initialize voice input handler.
        
        Args:
            energy_threshold: Minimum audio energy to consider for recording
            pause_threshold: Seconds of silence before phrase is considered complete
        """
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = energy_threshold
        self.recognizer.pause_threshold = pause_threshold
        self.recognizer.dynamic_energy_threshold = True
        self.microphone = None
        self._init_microphone()
    
    def _init_microphone(self):
        """Initialize microphone, handling errors gracefully."""
        try:
            self.microphone = sr.Microphone()
            print("🎤 Microphone initialized")
        except OSError as e:
            print(f"❌ Microphone error: {e}")
            print("   Make sure a microphone is connected and accessible.")
            self.microphone = None
    
    def calibrate_noise(self, duration=1.0):
        """
        Calibrate for ambient noise.
        
        Args:
            duration: Seconds to listen for ambient noise calibration
        """
        if not self.microphone:
            print("⚠️  No microphone available for calibration")
            return False
        
        print(f"🔇 Calibrating for ambient noise ({duration}s)...")
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=duration)
            print(f"✅ Calibrated. Energy threshold: {self.recognizer.energy_threshold:.0f}")
            return True
        except Exception as e:
            print(f"❌ Calibration failed: {e}")
            return False
    
    def listen_once(self, timeout=5, phrase_time_limit=10):
        """
        Listen for a single voice command.
        
        Args:
            timeout: Max seconds to wait for speech to start
            phrase_time_limit: Max seconds for the entire phrase
            
        Returns:
            Transcribed text or None if failed
        """
        if not self.microphone:
            print("⚠️  No microphone available")
            return None
        
        print("🎤 Listening... (speak now)")
        
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
            
            print("🔄 Processing speech...")
            text = self.recognizer.recognize_google(audio)
            print(f"📝 Heard: \"{text}\"")
            return text.strip()
            
        except sr.WaitTimeoutError:
            print("⏰ No speech detected (timeout)")
            return None
        except sr.UnknownValueError:
            print("❓ Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"❌ Speech recognition API error: {e}")
            return None
        except Exception as e:
            print(f"❌ Voice input error: {e}")
            return None
    
    def listen_continuous(self, callback, stop_phrases=None):
        """
        Continuously listen and execute callback for each command.
        
        Args:
            callback: Function to call with transcribed text
            stop_phrases: List of phrases that stop listening (e.g., ["stop", "quit"])
        """
        if stop_phrases is None:
            stop_phrases = ["stop listening", "quit", "exit"]
        
        print("🎧 Continuous listening mode. Say 'stop listening' to exit.")
        
        while True:
            text = self.listen_once()
            
            if text is None:
                continue
            
            # Check for stop phrases
            text_lower = text.lower()
            if any(phrase in text_lower for phrase in stop_phrases):
                print("👋 Stopping voice input")
                break
            
            # Execute callback
            try:
                callback(text)
            except KeyboardInterrupt:
                print("\n⚠️  Interrupted")
                break
            except Exception as e:
                print(f"❌ Callback error: {e}")
    
    def is_available(self):
        """Check if voice input is available."""
        return self.microphone is not None


def test_voice():
    """Standalone test for voice input."""
    print("\n" + "=" * 50)
    print("🎤 Voice Input Test")
    print("=" * 50 + "\n")
    
    voice = VoiceInput()
    
    if not voice.is_available():
        print("❌ Voice input not available")
        return False
    
    voice.calibrate_noise()
    
    print("\n📢 Say something to test voice recognition...\n")
    result = voice.listen_once()
    
    if result:
        print(f"\n✅ Success! You said: \"{result}\"")
        return True
    else:
        print("\n❌ Test failed - no speech recognized")
        return False


if __name__ == "__main__":
    try:
        success = test_voice()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n👋 Test cancelled")
        sys.exit(0)
