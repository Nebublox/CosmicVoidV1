# cosmic_logging.py - CosmicVoidV1 Logging Setup
import os
import sys
import faulthandler
import logging
import shutil
from logging.handlers import TimedRotatingFileHandler

# Dump Python traceback on SIGSEGV/SIGFPE/SIGABRT
faulthandler.enable()

_startup_log = None
try:
    os.makedirs('user/logs', exist_ok=True)
    _startup_log = open('user/logs/startup_errors.log', 'a', encoding='utf-8')
    _startup_log.write(f"\n--- CosmicVoidV1 Startup ---\n")
except Exception:
    pass

def _log_startup_error(msg):
    if _startup_log:
        _startup_log.write(f"{msg}\n")
        _startup_log.flush()
    print(msg, file=sys.stderr)

# System directories
_USER_DIRS = [
    'user/logs',
    'user/history',
    'user/public/avatars',
    'user/plugins',
    'user/plugin_state',
    'user/webui/plugins',
    'user/continuity',
    'user/ssl',
    'user/prompts',
    'user/toolsets',
    'user/personas',
    'user/spice_sets',
    'user/story_engine',
]
try:
    for d in _USER_DIRS:
        os.makedirs(d, exist_ok=True)
except Exception as e:
    _log_startup_error(f"Failed to create user dirs: {e}")

def _init_avatars():
    avatar_dir = 'user/public/avatars'
    static_dir = 'interfaces/web/static/users'
    for role in ('user', 'assistant'):
        for ext in ('.webp', '.jpg', '.png'):
            if os.path.exists(os.path.join(avatar_dir, f'{role}{ext}')):
                return 
    if not os.path.isdir(static_dir):
        return
    for role in ('user', 'assistant'):
        for ext in ('.webp', '.jpg', '.png'):
            src = os.path.join(static_dir, f'{role}{ext}')
            if os.path.exists(src):
                dst = os.path.join(avatar_dir, f'{role}{ext}')
                try: shutil.copy2(src, dst)
                except Exception: pass
                break 

_init_avatars()  

# Rebranded log file: cosmic_void.log
file_handler = TimedRotatingFileHandler(
    'user/logs/cosmic_void.log',
    when='midnight',
    interval=1,
    backupCount=30
)
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

class ColoredFormatter(logging.Formatter):
    """ANSI color formatter for terminal."""
    COLORS = {
        logging.DEBUG:    '\033[90m',   # Grey
        logging.INFO:     '\033[97m',   # White
        logging.WARNING:  '\033[93m',   # Yellow
        logging.ERROR:    '\033[91m',   # Red
        logging.CRITICAL: '\033[1;91m', # Bold Red
    }
    RESET = '\033[0m'

    def format(self, record):
        color = self.COLORS.get(record.levelno, '')
        msg = super().format(record)
        return f"{color}{msg}{self.RESET}" if color else msg

console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(ColoredFormatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

root_logger = logging.getLogger()
root_logger.setLevel(logging.INFO)

for handler in root_logger.handlers[:]:
    root_logger.removeHandler(handler)

root_logger.addHandler(file_handler)
root_logger.addHandler(console_handler)

logging.getLogger('uvicorn.access').setLevel(logging.WARNING)

if sys.platform == 'win32':
    class _WinAsyncioFilter(logging.Filter):
        _suppress = ('ConnectionResetError', '_ProactorBasePipeTransport', 'WinError 10054')
        def filter(self, record):
            msg = str(getattr(record, 'msg', ''))
            if any(s in msg for s in self._suppress): return False
            if record.exc_info:
                exc_text = str(record.exc_info[1]) if record.exc_info[1] else ''
                if any(s in exc_text for s in self._suppress): return False
            return True
    logging.getLogger('asyncio').addFilter(_WinAsyncioFilter())