import speech_recognition as sr
import cv2
import sys
import time

# --- Configure Video State Manager ---
# Make sure you place these MP4 files inside the exact same folder!
VIDEO_PATHS = {
    "idle": "idle.mp4",
    "dracarys": "dracarys.mp4",
    "jaros": "jaros.mp4",
    "dohaeras": "idle.mp4"  # Using idle as placeholder for dohaeras
}

current_state = "idle"
state_start_time = 0
ANIMATION_DURATION = 5.0 # Reset to idle automatically after 5 seconds of fire/movement

# Initialize the video capture object with the default loop
cap = cv2.VideoCapture(VIDEO_PATHS["idle"])

def change_dragon_state(new_state):
    global current_state, cap, state_start_time
    if current_state != new_state:
        current_state = new_state
        state_start_time = time.time()
        cap.release() # Close old file stream
        cap = cv2.VideoCapture(VIDEO_PATHS[new_state]) # Stream new video action

# --- Setup Background Audio Listening ---
recognizer = sr.Recognizer()
microphone = sr.Microphone()

with microphone as source:
    print("Calibrating cave echoes (ambient noise)...")
    recognizer.adjust_for_ambient_noise(source, duration=1.5)

def speech_callback(recognizer, audio):
    try:
        command = recognizer.recognize_google(audio).lower()
        print(f"Heard: '{command}'")
        
        # Open voice trigger logic: Check for word fragments to catch misheard phrases
        if "cannibal" in command or "canibol" in command or "jarvis" in command:
            
            if "dracarys" in command or "fire" in command or "carys" in command:
                print("🔥 COMMAND ACCEPTED: DRACARYS!")
                change_dragon_state("dracarys")
                
            elif "jaros" in command or "jharo" in command or "forward" in command or "approach" in command:
                print("🐾 COMMAND ACCEPTED: JAROS!")
                change_dragon_state("jaros")
                
            elif "dohaeras" in command or "serve" in command or "bow" in command:
                print("🐉 COMMAND ACCEPTED: DOHAERAS")
                change_dragon_state("dohaeras")
                
    except sr.UnknownValueError:
        pass 
    except sr.RequestError:
        print("Voice services connection error.")

# Open background microphone thread
stop_listening = recognizer.listen_in_background(microphone, speech_callback)

# --- Main Cinematic Render Window Loop ---
def run_cannibal():
    global cap, current_state
    print("\n[The Cannibal is awake inside his chamber. Speak to him...]")
    
    # Create an active native window for video display
    cv2.namedWindow("The Cannibal's Lair", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("The Cannibal's Lair", 1024, 768)

    while True:
        # 1. Read the next upcoming video frame
        ret, frame = cap.read()
        
        # If video ends or animation duration finishes, snap back to looping idle clip
        if not ret or (current_state != "idle" and (time.time() - state_start_time > ANIMATION_DURATION)):
            change_dragon_state("idle")
            ret, frame = cap.read()

        # 2. Add an elegant heads-up UI display frame over the raw video matrix
        status_text = f"CRITICAL SYSTEM STATUS: {current_state.upper()}"
        if current_state == "idle":
            color = (180, 180, 180) # Grey
        elif current_state == "dracarys":
            color = (0, 69, 255) # Fiery Orange/Red
        else:
            color = (255, 200, 100) # Electric Cyan
            
        cv2.putText(frame, status_text, (40, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2, cv2.LINE_AA)
        cv2.putText(frame, "Awaiting High Valyrian input...", (40, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1, cv2.LINE_AA)

        # 3. Output frame buffer to window
        cv2.imshow("The Cannibal's Lair", frame)

        # 4. Stay locked tightly at roughly 30 FPS / Break loop if user hits Escape key
        key = cv2.waitKey(30) & 0xFF
        if key == 27: # 27 is the ASCII value for the 'Esc' key
            break

    # Clean up background system tasks on closure
    stop_listening(wait_for_stop=False)
    cap.release()
    cv2.destroyAllWindows()
    sys.exit()

if __name__ == "__main__":
    run_cannibal()