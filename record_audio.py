import sounddevice as sd
from scipy.io.wavfile import write

# Audio recording settings
sample_rate = 16000  # Samples per second (16 kHz)
duration = 5          # Recording duration in seconds
total_samples = sample_rate * duration

print("Recording started...")

# Record 5 seconds of mono audio
audio = sd.rec(
    frames=total_samples,
    samplerate=sample_rate,
    channels=1,
    dtype="float32"
)

# Wait until recording is complete
sd.wait()

print("Recording finished.")
print("Audio shape:", audio.shape)
print("Audio dtype:", audio.dtype)

# Save the recording as a WAV file
write("recording.wav", sample_rate, audio)

print("Saved recording.wav")
