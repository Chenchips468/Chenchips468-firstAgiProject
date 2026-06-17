import numpy as np
import wave
import os

# Audio Constants
SAMPLE_RATE = 44100
BPM = 100                     # A majestic, sweeping tempo
BEAT_DURATION = 60.0 / BPM    # 0.60 seconds per beat

def note_to_freq(note):
    return 440.0 * (2.0 ** ((note - 69) / 12.0))

# ----------------------------------------------------
# Instrument Synthesizers
# ----------------------------------------------------

def synth_flute(t, freq):
    """Flute lead: pure tones with gentle vibrato and soft breathy harmonics."""
    vib = 1.0 + 0.004 * np.sin(2 * np.pi * 5.8 * t)
    f = freq * vib
    signal = (
        np.sin(2 * np.pi * f * t) +
        0.18 * np.sin(2 * np.pi * 2 * f * t) +
        0.25 * np.sin(2 * np.pi * 3 * f * t) +
        0.08 * np.sin(2 * np.pi * 4 * f * t)
    )
    return signal

def synth_violin_section(t, freq):
    """Soaring strings ensemble playing the melody."""
    vibrato_depth = 0.007 * (1.0 - np.exp(-t / 0.15))
    vib = 1.0 + vibrato_depth * np.sin(2 * np.pi * 5.8 * t)
    
    signal = np.zeros_like(t)
    detunes = [1.0, 1.003, 0.997]
    weights = [1.0, 0.6, 0.6]
    
    for detune, weight in zip(detunes, weights):
        f = freq * detune * vib
        voice = np.zeros_like(t)
        for h in range(1, 7):
            voice += (1.0 / (h ** 1.2)) * np.sin(2 * np.pi * h * f * t)
        signal += voice * weight
    return signal / sum(weights)

def synth_string_pad(t, freq):
    """Soft warm backdrop string pad."""
    signal = np.zeros_like(t)
    detunes = [1.0, 1.002, 0.998]
    weights = [1.0, 0.5, 0.5]
    for detune, weight in zip(detunes, weights):
        f = freq * detune
        voice = np.zeros_like(t)
        for h in range(1, 4):
            voice += (1.0 / (h ** 1.6)) * np.sin(2 * np.pi * h * f * t)
        signal += voice * weight
    return signal / sum(weights)

def synth_harp(t, freq):
    """Warm, finger-plucked harp chord companion."""
    wave_data = (
        np.sin(2 * np.pi * freq * t) +
        0.30 * np.sin(2 * np.pi * 2 * freq * t) +
        0.10 * np.sin(2 * np.pi * 3 * freq * t)
    )
    envelope = np.exp(-t / 0.8)  # Slow acoustic decay
    attack_samples = int(0.005 * SAMPLE_RATE)
    if len(t) > attack_samples:
        envelope[:attack_samples] *= np.linspace(0.0, 1.0, attack_samples)
    return wave_data * envelope

def synth_piano_background(t, freq):
    """Distant piano: high-passed and slightly soft for background arpeggios."""
    wave_data = (
        np.sin(2 * np.pi * freq * t) +
        0.45 * np.sin(2 * np.pi * 2 * freq * t) +
        0.20 * np.sin(2 * np.pi * 3 * freq * t)
    )
    envelope = np.exp(-t / 0.40)
    attack_samples = int(0.003 * SAMPLE_RATE)
    if len(t) > attack_samples:
        envelope[:attack_samples] *= np.linspace(0.0, 1.0, attack_samples)
    # Simple high-pass (differentiate) to take out mud and make it sparkly
    hp = np.diff(wave_data * envelope, prepend=0.0)
    return hp

def synth_guitar_chug_background(t, freq):
    """Distant distorted guitar chug (moderately filtered to sit in background)."""
    chord = np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * 1.5 * freq * t)
    distorted = np.tanh(chord * 12.0)
    # A tighter low-pass filter (kernel size 5) to allow more definition
    hp = np.diff(distorted, prepend=0.0)
    kernel_size = 5
    kernel = np.ones(kernel_size) / kernel_size
    cab = np.convolve(hp, kernel, mode='same')
    return cab

def synth_kick(t):
    """Drum Kick: quick pitch sweep and rapid decay."""
    freq = 150.0 * np.exp(-t / 0.025) + 45.0
    phase = 2 * np.pi * np.cumsum(freq) / SAMPLE_RATE
    envelope = np.exp(-t / 0.12)
    return np.sin(phase) * envelope

def synth_snare(t):
    """Drum Snare: mix of fundamental tone and high-passed white noise snap."""
    tone = np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.04)
    noise = np.random.normal(0, 0.85, len(t))
    noise_hp = np.diff(noise, prepend=0.0)
    noise_signal = noise_hp * np.exp(-t / 0.12)
    return tone * 0.40 + noise_signal * 0.60

def synth_hihat(t):
    """Drum Hi-hat: ultra-short high-passed white noise click."""
    noise = np.random.normal(0, 0.80, len(t))
    noise_hp = np.diff(noise, prepend=0.0)
    envelope = np.exp(-t / 0.015)
    return noise_hp * envelope

def synth_timpani(t):
    """Deep timpani for measure accents."""
    freq = 64.0 - 15.0 * (1.0 - np.exp(-t / 0.05))
    phase = 2 * np.pi * np.cumsum(freq) / SAMPLE_RATE
    noise = np.random.normal(0, 0.3, len(t))
    noise_env = np.exp(-t / 0.015)
    tone_signal = np.sin(phase) * np.exp(-t / 0.5)
    return tone_signal * 0.9 + noise * noise_env * 0.1

# ----------------------------------------------------
# Global Rendering Helpers
# ----------------------------------------------------

def add_melody_note(buffer, pitch, start_beat, duration_beats, volume, instrument='violin', pan=0.0):
    start_time = start_beat * BEAT_DURATION
    duration_time = duration_beats * BEAT_DURATION
    
    start_sample = int(start_time * SAMPLE_RATE)
    num_samples = int(duration_time * SAMPLE_RATE)
    
    if start_sample >= len(buffer):
        return
    if start_sample + num_samples > len(buffer):
        num_samples = len(buffer) - start_sample
        
    t = np.arange(num_samples) / SAMPLE_RATE
    freq = note_to_freq(pitch)
    
    if instrument == 'flute':
        wave_data = synth_flute(t, freq)
        attack_samples = int(0.045 * SAMPLE_RATE)
        release_samples = int(0.050 * SAMPLE_RATE)
    elif instrument == 'violin':
        wave_data = synth_violin_section(t, freq)
        attack_samples = int(0.070 * SAMPLE_RATE)
        release_samples = int(0.090 * SAMPLE_RATE)
    else:
        wave_data = np.sin(2 * np.pi * freq * t)
        attack_samples = int(0.010 * SAMPLE_RATE)
        release_samples = int(0.010 * SAMPLE_RATE)
        
    envelope = np.ones(num_samples)
    if num_samples > attack_samples:
        envelope[:attack_samples] = np.linspace(0.0, 1.0, attack_samples)
    if num_samples > release_samples:
        envelope[-release_samples:] = np.linspace(1.0, 0.0, release_samples)
        
    signal = wave_data * envelope * volume
    
    angle = (pan + 1.0) * np.pi / 4.0
    left_gain = np.cos(angle)
    right_gain = np.sin(angle)
    
    buffer[start_sample:start_sample+num_samples, 0] += signal * left_gain
    buffer[start_sample:start_sample+num_samples, 1] += signal * right_gain

def add_string_pad(buffer, chord_pitches, start_beat, duration_beats, volume):
    for pitch in chord_pitches:
        pan = -0.35 if pitch % 2 == 0 else 0.35
        
        start_time = start_beat * BEAT_DURATION
        duration_time = duration_beats * BEAT_DURATION
        
        start_sample = int(start_time * SAMPLE_RATE)
        num_samples = int(duration_time * SAMPLE_RATE)
        
        if start_sample >= len(buffer):
            continue
        if start_sample + num_samples > len(buffer):
            num_samples = len(buffer) - start_sample
            
        t = np.arange(num_samples) / SAMPLE_RATE
        freq = note_to_freq(pitch)
        
        wave_data = synth_string_pad(t, freq)
        
        attack_samples = int(0.25 * SAMPLE_RATE)
        release_samples = int(0.25 * SAMPLE_RATE)
        envelope = np.ones(num_samples)
        
        if num_samples > attack_samples:
            envelope[:attack_samples] = np.linspace(0.0, 1.0, attack_samples)
        if num_samples > release_samples:
            envelope[-release_samples:] = np.linspace(1.0, 0.0, release_samples)
            
        signal = wave_data * envelope * volume
        
        angle = (pan + 1.0) * np.pi / 4.0
        left_gain = np.cos(angle)
        right_gain = np.sin(angle)
        
        buffer[start_sample:start_sample+num_samples, 0] += signal * left_gain
        buffer[start_sample:start_sample+num_samples, 1] += signal * right_gain

def add_harp_chord(buffer, chord_pitches, start_beat, volume=0.28):
    """Add arpeggiated harp notes on measure entry."""
    for idx, pitch in enumerate(chord_pitches):
        # Arpeggiate downbeat chords slightly
        note_start = start_beat + idx * 0.15
        pan = -0.4 + 0.8 * (idx / (len(chord_pitches) - 1))
        
        start_time = note_start * BEAT_DURATION
        duration_time = 2.0 * BEAT_DURATION
        
        start_sample = int(start_time * SAMPLE_RATE)
        num_samples = int(duration_time * SAMPLE_RATE)
        
        if start_sample >= len(buffer):
            continue
        if start_sample + num_samples > len(buffer):
            num_samples = len(buffer) - start_sample
            
        t = np.arange(num_samples) / SAMPLE_RATE
        freq = note_to_freq(pitch)
        
        wave_data = synth_harp(t, freq)
        signal = wave_data * volume
        
        angle = (pan + 1.0) * np.pi / 4.0
        left_gain = np.cos(angle)
        right_gain = np.sin(angle)
        
        buffer[start_sample:start_sample+num_samples, 0] += signal * left_gain
        buffer[start_sample:start_sample+num_samples, 1] += signal * right_gain

def add_background_piano_run(buffer, pitches, start_beat, volume=0.20):
    """Iconic JRPG piano run layered clearly in the background."""
    for idx, pitch in enumerate(pitches):
        note_start = start_beat + idx * 0.25
        pan = -0.55 + 1.10 * (idx / (len(pitches) - 1))
        
        start_time = note_start * BEAT_DURATION
        duration_time = 1.0 * BEAT_DURATION
        
        start_sample = int(start_time * SAMPLE_RATE)
        num_samples = int(duration_time * SAMPLE_RATE)
        
        if start_sample >= len(buffer):
            continue
        if start_sample + num_samples > len(buffer):
            num_samples = len(buffer) - start_sample
            
        t = np.arange(num_samples) / SAMPLE_RATE
        freq = note_to_freq(pitch)
        
        wave_data = synth_piano_background(t, freq)
        signal = wave_data * volume
        
        angle = (pan + 1.0) * np.pi / 4.0
        left_gain = np.cos(angle)
        right_gain = np.sin(angle)
        
        buffer[start_sample:start_sample+num_samples, 0] += signal * left_gain
        buffer[start_sample:start_sample+num_samples, 1] += signal * right_gain

def add_background_guitar_chug(buffer, pitches, start_beat, duration_beats, volume=0.08, pan=0.35):
    for pitch in pitches:
        start_time = start_beat * BEAT_DURATION
        duration_time = duration_beats * BEAT_DURATION
        
        start_sample = int(start_time * SAMPLE_RATE)
        num_samples = int(duration_time * SAMPLE_RATE)
        
        if start_sample >= len(buffer):
            continue
        if start_sample + num_samples > len(buffer):
            num_samples = len(buffer) - start_sample
            
        t = np.arange(num_samples) / SAMPLE_RATE
        freq = note_to_freq(pitch)
        
        wave_data = synth_guitar_chug_background(t, freq)
        
        # Fast chug decay envelope
        envelope = np.exp(-t / 0.12)
        attack_samples = int(0.003 * SAMPLE_RATE)
        if len(t) > attack_samples:
            envelope[:attack_samples] *= np.linspace(0.0, 1.0, attack_samples)
            
        signal = wave_data * envelope * volume
        
        angle = (pan + 1.0) * np.pi / 4.0
        left_gain = np.cos(angle)
        right_gain = np.sin(angle)
        
        buffer[start_sample:start_sample+num_samples, 0] += signal * left_gain
        buffer[start_sample:start_sample+num_samples, 1] += signal * right_gain

def add_kick_hit(buffer, beat, volume=0.22):
    start_time = beat * BEAT_DURATION
    duration_time = 0.22
    
    start_sample = int(start_time * SAMPLE_RATE)
    num_samples = int(duration_time * SAMPLE_RATE)
    
    if start_sample >= len(buffer):
        return
    if start_sample + num_samples > len(buffer):
        num_samples = len(buffer) - start_sample
        
    t = np.arange(num_samples) / SAMPLE_RATE
    wave_data = synth_kick(t)
    signal = wave_data * volume
    
    buffer[start_sample:start_sample+num_samples, 0] += signal * 0.707
    buffer[start_sample:start_sample+num_samples, 1] += signal * 0.707

def add_snare_hit(buffer, beat, volume=0.18):
    start_time = beat * BEAT_DURATION
    duration_time = 0.35
    
    start_sample = int(start_time * SAMPLE_RATE)
    num_samples = int(duration_time * SAMPLE_RATE)
    
    if start_sample >= len(buffer):
        return
    if start_sample + num_samples > len(buffer):
        num_samples = len(buffer) - start_sample
        
    t = np.arange(num_samples) / SAMPLE_RATE
    wave_data = synth_snare(t)
    signal = wave_data * volume
    
    buffer[start_sample:start_sample+num_samples, 0] += signal * 0.707
    buffer[start_sample:start_sample+num_samples, 1] += signal * 0.707

def add_hihat_hit(buffer, beat, volume=0.05):
    start_time = beat * BEAT_DURATION
    duration_time = 0.05
    
    start_sample = int(start_time * SAMPLE_RATE)
    num_samples = int(duration_time * SAMPLE_RATE)
    
    if start_sample >= len(buffer):
        return
    if start_sample + num_samples > len(buffer):
        num_samples = len(buffer) - start_sample
        
    t = np.arange(num_samples) / SAMPLE_RATE
    wave_data = synth_hihat(t)
    signal = wave_data * volume
    
    angle = (-0.18 + 1.0) * np.pi / 4.0
    left_gain = np.cos(angle)
    right_gain = np.sin(angle)
    
    buffer[start_sample:start_sample+num_samples, 0] += signal * left_gain
    buffer[start_sample:start_sample+num_samples, 1] += signal * right_gain

def add_timpani_hit(buffer, beat, volume=0.45):
    start_time = beat * BEAT_DURATION
    duration_time = 2.0 * BEAT_DURATION
    
    start_sample = int(start_time * SAMPLE_RATE)
    num_samples = int(duration_time * SAMPLE_RATE)
    
    if start_sample >= len(buffer):
        return
    if start_sample + num_samples > len(buffer):
        num_samples = len(buffer) - start_sample
        
    t = np.arange(num_samples) / SAMPLE_RATE
    wave_data = synth_timpani(t)
    signal = wave_data * volume
    
    buffer[start_sample:start_sample+num_samples, 0] += signal * 0.707
    buffer[start_sample:start_sample+num_samples, 1] += signal * 0.707

def add_cymbal_swell(buffer, peak_beat, rise_beats=2.0, fall_beats=1.5, volume=0.10):
    peak_time = peak_beat * BEAT_DURATION
    rise_time = rise_beats * BEAT_DURATION
    fall_time = fall_beats * BEAT_DURATION
    
    start_time = peak_time - rise_time
    end_time = peak_time + fall_time
    
    start_sample = int(start_time * SAMPLE_RATE)
    end_sample = int(end_time * SAMPLE_RATE)
    num_samples = end_sample - start_sample
    
    if start_sample >= len(buffer) or num_samples <= 0:
        return
        
    t = np.arange(num_samples) / SAMPLE_RATE
    peak_sample_offset = int(rise_time * SAMPLE_RATE)
    
    noise = np.random.normal(0, 0.45, num_samples)
    noise_hp = np.diff(noise, prepend=0.0)
    
    envelope = np.zeros(num_samples)
    envelope[:peak_sample_offset] = np.exp(np.linspace(-4.5, 0.0, peak_sample_offset))
    fall_samples = num_samples - peak_sample_offset
    envelope[peak_sample_offset:] = np.exp(np.linspace(0.0, -5.5, fall_samples))
    
    signal = noise_hp * envelope * volume
    
    pan = np.linspace(-0.6, 0.6, num_samples)
    angle = (pan + 1.0) * np.pi / 4.0
    left_gain = np.cos(angle)
    right_gain = np.sin(angle)
    
    actual_samples = min(len(buffer) - start_sample, num_samples)
    buffer[start_sample:start_sample+actual_samples, 0] += signal[:actual_samples] * left_gain[:actual_samples]
    buffer[start_sample:start_sample+actual_samples, 1] += signal[:actual_samples] * right_gain[:actual_samples]

# ----------------------------------------------------
# Diatonic Harmony Builder (C Minor)
# ----------------------------------------------------

def get_harmony_note(pitch):
    scale = [0, 2, 3, 5, 7, 8, 10]
    note_octave = pitch // 12
    note_pitch = pitch % 12
    try:
        idx = scale.index(note_pitch)
    except ValueError:
        return pitch + 7
    harm_idx = (idx + 2) % len(scale)
    harm_pitch = scale[harm_idx]
    octave_offset = 1 if (idx + 2 >= len(scale)) else 0
    return (note_octave + octave_offset) * 12 + harm_pitch

# ----------------------------------------------------
# Reverb Space
# ----------------------------------------------------

def apply_stereo_delay(buffer, delay_time_left, delay_time_right, feedback, dry_wet):
    samples_left = int(delay_time_left * SAMPLE_RATE)
    samples_right = int(delay_time_right * SAMPLE_RATE)
    
    out_buffer = buffer.copy()
    
    delay_line_left = np.zeros(len(buffer))
    for i in range(samples_left, len(buffer)):
        delay_line_left[i] = buffer[i - samples_left, 0] + delay_line_left[i - samples_left] * feedback
        
    delay_line_right = np.zeros(len(buffer))
    for i in range(samples_right, len(buffer)):
        delay_line_right[i] = buffer[i - samples_right, 1] + delay_line_right[i - samples_right] * feedback
        
    out_buffer[:, 0] = (1.0 - dry_wet) * buffer[:, 0] + dry_wet * delay_line_left
    out_buffer[:, 1] = (1.0 - dry_wet) * buffer[:, 1] + dry_wet * delay_line_right
    
    return out_buffer

def apply_ambient_reverb(buffer):
    """Simulate concert hall acoustics using multi-stage delay networks."""
    out = buffer.copy()
    # Ping-pong reflections
    out = apply_stereo_delay(out, delay_time_left=0.25, delay_time_right=0.38, feedback=0.38, dry_wet=0.22)
    # Huge cathedral wash
    out = apply_stereo_delay(out, delay_time_left=0.60, delay_time_right=0.78, feedback=0.48, dry_wet=0.25)
    return out

# ----------------------------------------------------
# Main Program
# ----------------------------------------------------

def main():
    print("Orchestrating Happy Birthday in foreground with audible JRPG battle elements in background...")
    # 38 beats total at 100 BPM (approx 22.8 seconds)
    total_beats = 38.0
    total_samples = int(total_beats * BEAT_DURATION * SAMPLE_RATE)
    audio_data = np.zeros((total_samples, 2), dtype=np.float64)
    
    # 1. Background Piano Runs (Those Who Fight Motif) - Boosted to 0.20
    c_min_arp = [48, 51, 55, 60, 62, 63, 67, 72, 70, 67, 63, 62, 60, 55, 51, 48]
    bb_maj_arp = [46, 50, 53, 58, 60, 62, 65, 70, 68, 65, 62, 60, 58, 53, 50, 46]
    ab_maj_arp = [44, 48, 51, 56, 58, 60, 63, 68, 67, 63, 60, 58, 56, 51, 48, 44]
    
    print("Adding background piano arpeggios...")
    for m in range(9):
        start_beat = m * 4.0 + 2.0  # Starts after the intro pad swells in
        if m in [0, 1, 5, 8]:
            arp = c_min_arp
        elif m in [2, 4, 7]:
            arp = bb_maj_arp
        elif m in [3, 6]:
            arp = ab_maj_arp
            
        # Add 16th-note background runs (boosted volume)
        add_background_piano_run(audio_data, arp, start_beat, volume=0.20)
        
    # 2. Background Distorted Guitar Chugs - Boosted to 0.08
    print("Adding background guitar chugs...")
    for m in range(9):
        start_beat = m * 4.0 + 2.0
        if m in [0, 1, 5, 8]:
            chord = [48, 55]  # C5
        elif m in [2, 4, 7]:
            chord = [46, 53]  # Bb5
        elif m in [3, 6]:
            chord = [44, 51]  # Ab5
            
        # Soft chugs on every 8th note
        for offset in [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]:
            add_background_guitar_chug(audio_data, chord, start_beat + offset, duration_beats=0.3, volume=0.08)
            
    # 3. Background JRPG Rock Drums (Kick, Snare, Hi-hats) - Added back at low volume
    print("Adding background JRPG rock drums...")
    for m in range(9):
        start_beat = m * 4.0 + 2.0
        
        # 8th-note hi-hats
        for b in range(8):
            add_hihat_hit(audio_data, start_beat + b * 0.5, volume=0.05)
            
        # Syncopated double kick pattern (low volume)
        add_kick_hit(audio_data, start_beat + 0.0, volume=0.22)
        add_kick_hit(audio_data, start_beat + 1.5, volume=0.18)
        add_kick_hit(audio_data, start_beat + 2.0, volume=0.22)
        if m < 8:
            add_kick_hit(audio_data, start_beat + 3.5, volume=0.18)
            
        # Snare snaps on beats 2 and 4 (low volume)
        add_snare_hit(audio_data, start_beat + 1.0, volume=0.18)
        add_snare_hit(audio_data, start_beat + 3.0, volume=0.18)
        
    # 4. Foreground Strings Pad
    print("Adding foreground strings pad...")
    chords_timeline = [
        ([48, 51, 55, 60], 0.0, 4.0, 0.15),   # C minor
        ([48, 51, 55, 60], 4.0, 4.0, 0.15),   # C minor
        ([46, 50, 53, 58], 8.0, 4.0, 0.15),   # Bb major
        ([44, 48, 51, 56], 12.0, 4.0, 0.18),  # Ab major
        ([46, 50, 53, 58], 16.0, 4.0, 0.18),  # Bb major
        ([48, 51, 55, 60], 20.0, 4.0, 0.18),  # C minor
        ([44, 48, 51, 56], 24.0, 4.0, 0.18),  # Ab major
        ([46, 50, 53, 58], 28.0, 4.0, 0.18),  # Bb major
        ([48, 51, 55, 60, 63, 67], 32.0, 6.0, 0.18), # Final C minor 9 held
    ]
    for chord, start, dur, vol in chords_timeline:
        add_string_pad(audio_data, chord, start, dur, vol)
        
    # 5. Foreground Harp Chords (Downbeats)
    print("Adding foreground harp chords...")
    for chord, start, _, _ in chords_timeline:
        add_harp_chord(audio_data, chord, start, volume=0.20)
        
    # 6. Foreground Timpani Hits & Cymbal Swells
    print("Adding timpani and cymbal swells...")
    timpani_timeline = [2.0, 6.0, 10.0, 14.0, 18.0, 22.0, 26.0, 30.0, 34.0]
    for beat in timpani_timeline:
        vol = 0.65 if beat in [22.0, 34.0] else 0.40
        add_timpani_hit(audio_data, beat, volume=vol)
        
    add_cymbal_swell(audio_data, 22.0, rise_beats=2.0, fall_beats=1.5, volume=0.10) # Climax entry
    add_cymbal_swell(audio_data, 34.0, rise_beats=2.0, fall_beats=2.0, volume=0.10) # Resolution entry
    
    # 7. Foreground Melody Leads (Woodwind Flute -> String/Brass chorus at climax)
    melody = [
        # Hap-py birth-day to you (starts on beat 5.0)
        (67, 5.0, 0.5), (67, 5.5, 0.5), (69, 6.0, 1.0), (67, 7.0, 1.0), (72, 8.0, 1.0), (70, 9.0, 3.0),
        
        # Hap-py birth-day to you
        (67, 13.0, 0.5), (67, 13.5, 0.5), (69, 14.0, 1.0), (67, 15.0, 1.0), (74, 16.0, 1.0), (72, 17.0, 3.0),
        
        # Hap-py birth-day dear [Name] (Harmony enters on beat 21.0)
        (67, 21.0, 0.5), (67, 21.5, 0.5), (79, 22.0, 1.0), (75, 23.0, 1.0), (72, 24.0, 1.0), (70, 25.0, 1.0), (68, 26.0, 2.0),
        
        # Hap-py birth-day to you
        (77, 28.0, 0.5), (77, 28.5, 0.5), (75, 29.0, 1.0), (72, 30.0, 1.0), (74, 31.0, 1.0), (72, 32.0, 4.0),
    ]
    
    print("Adding soaring foreground melody leads...")
    for pitch, start_beat, dur in melody:
        if start_beat < 21.0:
            # Verse: Pure Woodwind Flute with soft supporting solo violin
            add_melody_note(audio_data, pitch, start_beat, dur, volume=0.60, instrument='flute', pan=-0.12)
            add_melody_note(audio_data, pitch, start_beat, dur, volume=0.22, instrument='violin', pan=0.15)
        else:
            # Climax: Broad Violin Section panned left, woodwind flute panned right
            add_melody_note(audio_data, pitch, start_beat, dur, volume=0.68, instrument='violin', pan=-0.22)
            add_melody_note(audio_data, pitch, start_beat, dur, volume=0.45, instrument='flute', pan=0.22)
            
            # Harmonization in diatonic thirds
            harm_pitch = get_harmony_note(pitch)
            add_melody_note(audio_data, harm_pitch, start_beat, dur, volume=0.42, instrument='violin', pan=0.25)
            add_melody_note(audio_data, harm_pitch, start_beat, dur, volume=0.30, instrument='flute', pan=-0.25)
            
    # 8. Post-processing: Hall acoustics & Normalization
    print("Applying ambient concert hall reverb...")
    audio_data = apply_ambient_reverb(audio_data)
    
    # Smooth linear fade out over the last 2.0 seconds
    fade_seconds = 2.0
    fade_samples = int(fade_seconds * SAMPLE_RATE)
    fade_window = np.linspace(1.0, 0.0, fade_samples)
    audio_data[-fade_samples:, 0] *= fade_window
    audio_data[-fade_samples:, 1] *= fade_window
    
    print("Normalizing final mix levels...")
    max_val = np.max(np.abs(audio_data))
    if max_val > 0:
        audio_data = (audio_data / max_val) * 0.88
        
    audio_data_int = (audio_data * 32767).astype(np.int16)
    
    output_filename = 'happy_birthday.wav'
    print(f"Writing to {output_filename}...")
    with wave.open(output_filename, 'wb') as wav_file:
        wav_file.setnchannels(2)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(audio_data_int.tobytes())
        
    print("Done! Beautiful JRPG background hybrid compiled.")

if __name__ == '__main__':
    main()
