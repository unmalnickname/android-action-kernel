#!/usr/bin/env python3
"""
Tests for Voice Input Module
"""

import sys
import unittest
from unittest.mock import Mock, patch, MagicMock


class TestVoiceInput(unittest.TestCase):
    """Test cases for VoiceInput class."""
    
    @patch('voice.sr.Microphone')
    @patch('voice.sr.Recognizer')
    def test_init_creates_recognizer(self, mock_recognizer_class, mock_mic_class):
        """Test that VoiceInput initializes a recognizer and microphone."""
        from voice import VoiceInput
        
        voice = VoiceInput()
        
        mock_recognizer_class.assert_called_once()
        mock_mic_class.assert_called_once()
    
    @patch('voice.sr.Microphone')
    @patch('voice.sr.Recognizer')
    def test_is_available_with_mic(self, mock_recognizer_class, mock_mic_class):
        """Test is_available returns True when microphone exists."""
        from voice import VoiceInput
        
        voice = VoiceInput()
        
        self.assertTrue(voice.is_available())
    
    @patch('voice.sr.Microphone', side_effect=OSError("No mic"))
    @patch('voice.sr.Recognizer')
    def test_is_available_without_mic(self, mock_recognizer_class, mock_mic_class):
        """Test is_available returns False when no microphone."""
        from voice import VoiceInput
        
        voice = VoiceInput()
        
        self.assertFalse(voice.is_available())
    
    @patch('voice.sr.Microphone')
    @patch('voice.sr.Recognizer')
    def test_calibrate_noise(self, mock_recognizer_class, mock_mic_class):
        """Test noise calibration updates energy threshold."""
        from voice import VoiceInput
        
        mock_recognizer = Mock()
        mock_recognizer_class.return_value = mock_recognizer
        
        mock_mic = MagicMock()
        mock_mic_class.return_value = mock_mic
        
        voice = VoiceInput()
        result = voice.calibrate_noise(duration=0.5)
        
        self.assertTrue(result)
        mock_recognizer.adjust_for_ambient_noise.assert_called_once()
    
    @patch('voice.sr.Microphone')
    @patch('voice.sr.Recognizer')
    def test_listen_once_success(self, mock_recognizer_class, mock_mic_class):
        """Test successful speech recognition."""
        from voice import VoiceInput
        
        mock_recognizer = Mock()
        mock_recognizer.recognize_google.return_value = "open chrome"
        mock_recognizer_class.return_value = mock_recognizer
        
        mock_mic = MagicMock()
        mock_mic_class.return_value = mock_mic
        
        voice = VoiceInput()
        result = voice.listen_once()
        
        self.assertEqual(result, "open chrome")
    
    @patch('voice.sr.Microphone')
    @patch('voice.sr.Recognizer')
    def test_listen_once_timeout(self, mock_recognizer_class, mock_mic_class):
        """Test timeout when no speech detected."""
        import speech_recognition as sr
        from voice import VoiceInput
        
        mock_recognizer = Mock()
        mock_recognizer.listen.side_effect = sr.WaitTimeoutError("timeout")
        mock_recognizer_class.return_value = mock_recognizer
        
        mock_mic = MagicMock()
        mock_mic_class.return_value = mock_mic
        
        voice = VoiceInput()
        result = voice.listen_once()
        
        self.assertIsNone(result)


class TestVoiceIntegration(unittest.TestCase):
    """Integration tests for voice module."""
    
    def test_import_voice_module(self):
        """Test that voice module can be imported."""
        try:
            from voice import VoiceInput, test_voice
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"Failed to import voice module: {e}")
    
    def test_voice_input_has_required_methods(self):
        """Test VoiceInput has all required methods."""
        from voice import VoiceInput
        
        required_methods = [
            'listen_once',
            'listen_continuous', 
            'calibrate_noise',
            'is_available'
        ]
        
        for method in required_methods:
            self.assertTrue(
                hasattr(VoiceInput, method),
                f"VoiceInput missing required method: {method}"
            )


if __name__ == "__main__":
    unittest.main()
