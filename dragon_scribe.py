import sys
import os
import subprocess
import time
from google import genai

# ===============================================================================
#  ❶ AI CONFIGURATION (UPGRADED ENGINE)
# ===============================================================================
# Put your actual API key here inside the quotes
API_KEY = ""

client = genai.Client(api_key=API_KEY)
OUTPUT_FILE = r"E:\Cannibol\DragonCode.java"

def generate_and_open_code(spoken_prompt):
    print(f"\n[Dragon Scribe] Thinking about: '{spoken_prompt}'...")
    
    system_instruction = "You are a master Java programmer. Output ONLY raw Java code. Do not include markdown formatting like ```java. Do not include any explanations or conversational text."
    full_prompt = f"{system_instruction}\n\nUser Request: {spoken_prompt}"
    
    # Increased to 5 attempts to outlast longer server traffic jams
    max_retries = 5  
    
    for attempt in range(max_retries):
        try:
            # Calling the model using the new gemini-2.5-flash
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=full_prompt,
            )
            
            java_code = response.text.strip()

            # Safety cleanup (removes markdown backticks if AI sneaks them in)
            if java_code.startswith("```java\n"): 
                java_code = java_code[8:]
            elif java_code.startswith("```java"): 
                java_code = java_code[7:]
                
            if java_code.startswith("```\n"): 
                java_code = java_code[4:]
            elif java_code.startswith("```"): 
                java_code = java_code[3:]
                
            if java_code.endswith("```"): 
                java_code = java_code[:-3]
                
            java_code = java_code.strip()

            # Save the raw code
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                f.write(java_code)

            print("[Dragon Scribe] Code written. Opening VS Code...")
            subprocess.Popen(['code', OUTPUT_FILE], shell=True)
            
            return  # Success! Exit the function.

        except Exception as e:
            error_msg = str(e)
            # If it's a traffic jam (503) or a rate limit (429)
            if "503" in error_msg or "UNAVAILABLE" in error_msg or "429" in error_msg:
                # Exponential Backoff: Wait 5s, then 10s, then 15s, etc.
                wait_time = 5 * (attempt + 1)
                print(f"[Dragon Scribe] Server is busy (Attempt {attempt + 1}/{max_retries}). Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                # If it's a different error, print it and stop
                print(f"[ERROR] Dragon Scribe failed: {e}")
                return

    print("[ERROR] Dragon Scribe failed after 5 attempts. Google's servers are too crowded right now.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = " ".join(sys.argv[1:])
        generate_and_open_code(command)
    else:
        print("No prompt provided.")