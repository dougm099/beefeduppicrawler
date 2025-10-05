#!/usr/bin/env python3
"""
play_on_wifi.py

Runs at boot. Waits until network connectivity is available, then plays a sound
through the PiCrawler's robot HAT speaker.

Behavior:
 - Polls for general Internet connectivity by attempting to open a socket to 8.8.8.8:53.
 - On first successful connection, plays a WAV using `aplay`.
 - Optionally retries playing sound a few times if the player fails.
"""

import socket
import time
import subprocess
import os
import sys

# Config
CHECK_HOST = ("8.8.8.8", 53)   # Google's DNS (just for connection check)
CHECK_TIMEOUT = 3             # seconds for socket connect
POLL_INTERVAL = 2             # seconds between connectivity checks
SOUND_PATH = "/home/pi/picrawler/sounds/connect.wav"
MAX_PLAY_ATTEMPTS = 3
PLAY_CMD = ["aplay", SOUND_PATH]  # Use mpg123 if using mp3: ["mpg123", SOUND_PATH]

def has_internet():
    """Return True if we can open a socket to CHECK_HOST."""
    try:
        sock = socket.create_connection(CHECK_HOST, timeout=CHECK_TIMEOUT)
        sock.close()
        return True
    except Exception:
        return False

def play_sound():
    """Try to play the configured sound. Return True on success."""
    if not os.path.isfile(SOUND_PATH):
        print(f"[play_on_wifi] Sound file not found: {SOUND_PATH}", file=sys.stderr)
        return False

    for attempt in range(1, MAX_PLAY_ATTEMPTS+1):
        try:
            print(f"[play_on_wifi] Playing sound (attempt {attempt})...")
            r = subprocess.run(PLAY_CMD, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
            print("[play_on_wifi] play finished")
            return True
        except subprocess.CalledProcessError as e:
            print(f"[play_on_wifi] aplay failed: {e}; stderr={e.stderr.decode(errors='ignore')}", file=sys.stderr)
        except Exception as e:
            print(f"[play_on_wifi] Unexpected error while playing: {e}", file=sys.stderr)
        time.sleep(0.5)
    return False

def main():
    print("[play_on_wifi] started, waiting for network...")
    # Wait until we have internet connectivity
    while True:
        if has_internet():
            print("[play_on_wifi] network available")
            # Play once, then exit (if you want continuous monitoring, change behavior)
            success = play_sound()
            if not success:
                print("[play_on_wifi] Failed to play sound after attempts", file=sys.stderr)
            else:
                print("[play_on_wifi] Sound played successfully")
            break
        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    main()
