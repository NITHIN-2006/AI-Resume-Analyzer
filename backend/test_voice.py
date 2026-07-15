from app.services.voice_service import voice_service

audio_bytes = voice_service.synthesize_speech("Hello, this is a test of the interview voice system.")

with open("test_output.wav", "wb") as f:
    f.write(audio_bytes)

print(f"Wrote {len(audio_bytes)} bytes to test_output.wav")