import os
import time
import subprocess
import speech_recognition as sr
import pygame  
import difflib 
import sys

# ===============================================================================
#  ❶  PATH CONFIGURATION
# ===============================================================================
BLENDER_PATH   = r"E:\Cannibol\blender.exe" 
BLEND_FILE     = r"E:\Cannibol\3dmodels\cannibal_3d.blend"

FORWARD_SCRIPT = r"E:\Cannibol\blender_core.py"
RYBAS_SCRIPT   = r"E:\Cannibol\rybas_core.py"
SCRIBE_SCRIPT  = r"E:\Cannibol\dragon_scribe.py"  # <-- Added Scribe Script

PROJECT_FOLDER = r"E:\Cannibol"

# Sound Paths
SOUND_SLOW     = r"E:\Cannibol\slow_dragon.mp3"
SOUND_HARD     = r"E:\Cannibol\hard_dragon.mp3"
IDLE_NEW_AUDIO = r"E:\Cannibol\repeate_sound.wav"  

pygame.mixer.init()

def play_sound(file_path, loop=False):
    try:
        if os.path.exists(file_path):
            pygame.mixer.music.load(file_path)
            loops = -1 if loop else 0
            pygame.mixer.music.play(loops)
    except Exception:
        pass

def stop_all_sounds():
    try:
        pygame.mixer.music.stop()
    except Exception:
        pass

def launch_vs_code():
    subprocess.Popen(f'code "{PROJECT_FOLDER}"', shell=True)

def launch_blender(script_path):
    try:
        cmd = [BLENDER_PATH, BLEND_FILE, "--python", script_path]
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        print(f"[ERROR] Blender launch failed: {e}")

# ===============================================================================
#  ❷  TUNED ONE-SHOT VOICE MATRIX
# ===============================================================================

def master_voice_matrix():
    r = sr.Recognizer()
    
    r.dynamic_energy_threshold = True   
    r.pause_threshold = 0.5             

    kiras_variants = [
        "kiras", "kīrās", "keeras", "keras", "clearance", "glass", "kira", 
        "keyras", "eras", "heiras", "hearas", "key rise", "get ice"
    ]
    dohaeras_variants = [
        "dohaeras", "dohāerās", "doharas", "doharis", "toyotas", "areas", 
        "dohra", "do heras", "to heras"
    ]
    valyrian_sounds = [
        "naejot", "mazis", "māzīs", "mazes", "nijot", "jot", "majis", "neajot", 
        "ne jot mahasis", "mahasis", "ne jot", "night out", "magic", "nature mass",
        "near jot", "make it massive", "need separate"
    ]
    rybas_variants = [
        "rybas", "ribus", "reebas", "rye bass", "ryba", "reba", "rubas", 
        "riva", "rebus", "reverse", "rivers", "rybus", "right pass", "bribe us"
    ]

    print("\n====================================================")
    print("      VALYRIAN COHESION ENGINE: TUNED NOISE ISOLATION")
    print("====================================================")

    with sr.Microphone() as source:
        print("\n[!] CALIBRATING ROOM NOISE... PLEASE REMAIN SILENT FOR 2 SECONDS...")
        r.adjust_for_ambient_noise(source, duration=2.0)
        r.energy_threshold += 150 
        
        print(f"[✓] CALIBRATION COMPLETE. (Noise Floor Locked at: {int(r.energy_threshold)})")
        print(">>> MICROPHONE HOT. Speak your command...")

        while True:
            try:
                audio = r.listen(source, timeout=None, phrase_time_limit=4)
                text = r.recognize_google(audio).lower().strip()
                
                # STRICT PRIORITY 1: Kīrās (Standard VS Code Launch)
                if any(word in text for word in kiras_variants):
                    print(f"\n☉ EXECUTING: KĪRĀS ☉ (Heard: '{text}')")
                    stop_all_sounds() 
                    play_sound(SOUND_SLOW, loop=False)
                    launch_vs_code()

                # STRICT PRIORITY 2: AI Code Generation (Dragon Scribe)
                # Listens for "write" and either "java", "code", or "program"
                elif "write" in text and ("java" in text or "code" in text or "program" in text):
                    print(f"\n☉ EXECUTING: DRAGON SCRIBE ☉ (Heard: '{text}')")
                    # Send the exact spoken sentence to the AI script
                    subprocess.Popen([sys.executable, SCRIBE_SCRIPT, text])
                    
                # STRICT PRIORITY 3: Naejot Māzīs (Forward Stalk)
                elif any(word in text for word in valyrian_sounds):
                    print(f"\n☉ EXECUTING: NAEJOT MĀZĪS ☉ (Heard: '{text}')")
                    stop_all_sounds() 
                    
                    launch_blender(FORWARD_SCRIPT)
                    time.sleep(10.0)  
                    play_sound(IDLE_NEW_AUDIO, loop=True)
                    print("   [IDLE STATE: Playing 'repeate_sound.wav' Loop]")
                    
                # STRICT PRIORITY 4: Dohāerās (Other)
                elif any(word in text for word in dohaeras_variants):
                    print(f"\n☉ EXECUTING: DOHĀERĀS ☉ (Heard: '{text}')")
                    stop_all_sounds()
                    play_sound(SOUND_HARD, loop=False)

                # PRIORITY 5: Rybas (Throat Expose)
                else:
                    fuzzy_rybas = difflib.get_close_matches(text, ["rybas"], n=1, cutoff=0.6)
                    if fuzzy_rybas or any(word in text for word in rybas_variants):
                        print(f"\n☉ EXECUTING: RYBAS ☉ (Heard: '{text}')")
                        stop_all_sounds() 
                        
                        launch_blender(RYBAS_SCRIPT)
                        time.sleep(5.0)
                        play_sound(IDLE_NEW_AUDIO, loop=True)
                        print("   [IDLE STATE: Playing 'repeate_sound.wav' Loop]")

            except sr.UnknownValueError:
                continue  
            except Exception:
                time.sleep(1)
                continue

if __name__ == "__main__":
    master_voice_matrix()