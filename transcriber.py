import whisper
import os

# Model load karo (first time download hoga ~140MB)
def load_model():
    print("🔄 Whisper model load ho raha hai...")
    model = whisper.load_model("medium")
    print("✅ Model ready!")
    return model

# Audio transcribe karo
def transcribe_audio(audio_path: str) -> dict:
    # Check karo file exist karti hai ya nahi
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"❌ File nahi mili: {audio_path}")
    
    print(f"🎤 Transcribing: {audio_path}")
    
    model = load_model()
    
    # Transcribe
    result = model.transcribe(audio_path)
    
    transcript = {
        "text": result["text"].strip(),
        "language": result["language"],
        "segments": result["segments"]
    }
    
    print("✅ Transcription complete!")
    print(f"🌐 Language detected: {transcript['language']}")
    print(f"📝 Transcript preview: {transcript['text'][:200]}...")
    
    return transcript

# Test function
if __name__ == "__main__":
    # Test ke liye sample audio path
    test_audio = "uploads/test_hindi.mp3"    
    result = transcribe_audio(test_audio)
    print("\n--- FULL TRANSCRIPT ---")
    print(result["text"])