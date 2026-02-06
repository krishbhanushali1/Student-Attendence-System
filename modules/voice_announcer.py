"""
Voice Announcer Module
Handles text-to-speech announcements for attendance events
"""
import pyttsx3
import threading
import queue
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import VOICE_RATE, VOICE_VOLUME


class VoiceAnnouncer:
    """
    Text-to-speech announcer using pyttsx3
    Creates a new engine for each speech to avoid threading issues
    """
    
    def __init__(self):
        self.speech_queue = queue.Queue()
        self.is_running = True
        self.available = self._test_engine()
        self._start_worker_thread()
    
    def _test_engine(self):
        """Test if TTS engine is available"""
        try:
            engine = pyttsx3.init()
            engine.stop()
            return True
        except Exception as e:
            print(f"Warning: TTS engine not available - {e}")
            return False
    
    def _start_worker_thread(self):
        """Start the background worker thread for TTS"""
        self.worker_thread = threading.Thread(target=self._worker, daemon=True)
        self.worker_thread.start()
    
    def _worker(self):
        """Background worker to process speech queue"""
        while self.is_running:
            try:
                text = self.speech_queue.get(timeout=0.5)
                if text and self.available:
                    try:
                        # Create a fresh engine for each speech
                        engine = pyttsx3.init()
                        engine.setProperty('rate', VOICE_RATE)
                        engine.setProperty('volume', VOICE_VOLUME)
                        
                        # Try to set a good voice
                        voices = engine.getProperty('voices')
                        for voice in voices:
                            if 'english' in voice.name.lower() or 'david' in voice.name.lower():
                                engine.setProperty('voice', voice.id)
                                break
                        
                        engine.say(text)
                        engine.runAndWait()
                        engine.stop()
                    except Exception as e:
                        print(f"TTS Error: {e}")
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Worker error: {e}")
    
    def speak(self, text: str):
        """Add text to the speech queue"""
        if self.available:
            self.speech_queue.put(text)
    
    def announce_attendance(self, name: str):
        """Announce successful attendance marking"""
        self.speak(f"Attendance marked for {name}")
    
    def announce_already_marked(self, name: str):
        """Announce that attendance is already marked"""
        self.speak(f"{name}'s attendance is already marked for today")
    
    def announce_unknown(self):
        """Announce unknown face detection"""
        self.speak("Face not recognized. Please register first.")
    
    def announce_liveness_instruction(self):
        """Announce liveness check instruction"""
        self.speak("Please blink your eyes to verify")
    
    def announce_liveness_success(self):
        """Announce liveness check passed"""
        self.speak("Liveness verified")
    
    def announce_liveness_failed(self):
        """Announce liveness check failed"""
        self.speak("Liveness check failed. Please try again.")
    
    def announce_error(self, message: str):
        """Announce an error message"""
        self.speak(message)
    
    def announce_welcome(self):
        """Welcome announcement"""
        self.speak("Welcome to Student Attendance System")
    
    def stop(self):
        """Stop the announcer and worker thread"""
        self.is_running = False
