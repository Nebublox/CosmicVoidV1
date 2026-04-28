#!/usr/bin/env python3
# main.py - CosmicVoidV1 Runner
import sys
import subprocess
import signal
import time
import argparse
from pathlib import Path

IS_WINDOWS = sys.platform == 'win32'

# ANSI colors
PURPLE = '\033[95m'
YELLOW = '\033[93m'
RED = '\033[91m'
RESET = '\033[0m'

_runner_stopping = False
_child_process = None

CLEAN_EXIT_CODES = {0, -2, 130, -15, 143, -1, 129, 3221225786}

def log(msg, color=None):
    if IS_WINDOWS:
        print(f"[Runner] {msg}")
    else:
        prefix = f"{color}" if color else ""
        suffix = f"{RESET}" if color else ""
        print(f"{prefix}[Runner] {msg}{suffix}")

def handle_signal(signum, frame):
    global _runner_stopping
    _runner_stopping = True
    if _child_process and _child_process.poll() is None:
        try:
            if not IS_WINDOWS:
                _child_process.send_signal(signum)
        except (ProcessLookupError, OSError):
            pass

def run_core():
    global _child_process
    # Specifically looking for the rebranded core file
    script_path = Path(__file__).parent / "CosmicVoidV1.py"
    
    if not script_path.exists():
        log(f"ERROR: CosmicVoidV1.py not found at {script_path}", RED)
        return 1
    
    try:
        _child_process = subprocess.Popen(
            [sys.executable, str(script_path)],
            stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr
        )
        _child_process.wait()
        exit_code = _child_process.returncode
        _child_process = None
        return exit_code
    except KeyboardInterrupt:
        if _child_process and _child_process.poll() is None:
            try:
                _child_process.wait(timeout=5)
            except:
                _child_process.kill()
        return 0
    except Exception as e:
        log(f"CRITICAL: {e}", RED)
        return 1

def main():
    global _runner_stopping
    parser = argparse.ArgumentParser(description='CosmicVoidV1 Runner')
    parser.add_argument('--once', action='store_true')
    parser.add_argument('--max-crashes', type=int, default=5)
    args = parser.parse_args()
    
    signal.signal(signal.SIGINT, handle_signal)
    if hasattr(signal, 'SIGTERM'): signal.signal(signal.SIGTERM, handle_signal)
    
    log("CosmicVoidV1 Lifecycle Manager Active", PURPLE)
    
    consecutive_crashes = 0
    while True:
        _runner_stopping = False
        exit_code = run_core()
        
        if _runner_stopping or exit_code in CLEAN_EXIT_CODES:
            log("Shutdown complete.", PURPLE)
            sys.exit(0)
        
        if exit_code == 42:
            log("Core requested restart...", YELLOW)
            consecutive_crashes = 0
            time.sleep(1)
            continue
        
        consecutive_crashes += 1
        if consecutive_crashes >= args.max_crashes:
            log("Maximum crash threshold reached.", RED)
            sys.exit(1)
        
        wait_time = min(2 * (2 ** (consecutive_crashes - 1)), 32)
        log(f"Core failure. Recovering in {wait_time}s...", RED)
        time.sleep(wait_time)

if __name__ == "__main__":
    main()