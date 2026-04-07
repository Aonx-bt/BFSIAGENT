import os
import site
import sys

def apply_patch():
    """
    Automatically applies the necessary fix to the sarvam plugin on any environment.
    This fixes the 'audio/wav' vs 'audio/mpeg' and binary frame handling bug.
    """
    print(f"Checking for sarvam plugin in: {sys.prefix}")
    
    # Check both standard and library site-packages
    search_paths = site.getsitepackages()
    if sys.prefix not in search_paths:
        search_paths.append(os.path.join(sys.prefix, 'lib', 'python' + sys.version[:3], 'site-packages'))
    
    found = False
    for pkg_path in search_paths:
        sarvam_tts = os.path.join(pkg_path, "livekit/plugins/sarvam/tts.py")
        if os.path.exists(sarvam_tts):
            print(f"Found plugin at: {sarvam_tts}. Applying patch...")
            with open(sarvam_tts, "r") as f:
                content = f.read()

            # Patch 1: Correct MIME type
            if 'audio/wav' in content:
                content = content.replace('audio/wav', 'audio/mpeg')
            
            # Patch 2: Support binary messages (bulbul:v3 sends binary frames)
            if "if frame.type == aiohttp.WSMsgType.TEXT:" in content:
                content = content.replace(
                    "if frame.type == aiohttp.WSMsgType.TEXT:", 
                    "if frame.type in (aiohttp.WSMsgType.TEXT, aiohttp.WSMsgType.BINARY):"
                )
            
            with open(sarvam_tts, "w") as f:
                f.write(content)
            print("Successfully patched Sarvam TTS!")
            found = True
            break
            
    if not found:
        print("Warning: Could not find sarvam plugin file to patch. Handover might fail if not already fixed.")

if __name__ == "__main__":
    apply_patch()
