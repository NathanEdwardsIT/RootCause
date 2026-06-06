"""Application configuration and constants."""

from pathlib import Path

APP_NAME = "RootCause"
APP_VERSION = "1.0.0"
APP_TAGLINE = "Advanced PC Diagnostic Platform"

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "rootcause.db"
REPORTS_DIR = DATA_DIR / "reports"
LOGS_DIR = DATA_DIR / "logs"

# Ensure directories exist
for _dir in (DATA_DIR, REPORTS_DIR, LOGS_DIR):
    _dir.mkdir(parents=True, exist_ok=True)

# Health score weights (must sum to 1.0)
HEALTH_WEIGHTS = {
    "performance": 0.18,
    "storage": 0.15,
    "security": 0.18,
    "stability": 0.17,
    "updates": 0.12,
    "drivers": 0.10,
    "thermals": 0.10,
}

# Issue categories
ISSUE_CATEGORIES = [
    "Internet and Networking",
    "Windows Problems",
    "Performance Problems",
    "Hardware Problems",
    "Gaming Problems",
    "Audio Problems",
    "Display Problems",
    "Peripheral Problems",
    "Browser Problems",
    "Software Problems",
    "Security Problems",
    "Thermal Problems",
    "Battery Problems",
    "Unknown Issues",
]

# Subcategories per issue category (shared across UI and workflow catalog)
ISSUE_SUBCATEGORIES: dict[str, list[str]] = {
    "Internet and Networking": ["No Internet", "Slow Connection", "Wi-Fi Issues", "DNS Problems", "VPN Issues"],
    "Windows Problems": ["Blue Screen", "Update Failures", "Boot Issues", "Error Messages", "Activation"],
    "Performance Problems": ["Slow Boot", "High CPU", "High Memory", "Disk Slowness", "General Sluggishness"],
    "Hardware Problems": ["Drive Failure", "RAM Issues", "GPU Problems", "USB Not Working", "Overheating"],
    "Gaming Problems": ["Low FPS", "Stuttering", "Crashes", "Input Lag", "Shader Errors"],
    "Audio Problems": ["No Sound", "Crackling", "Wrong Device", "Microphone Issues"],
    "Display Problems": ["No Signal", "Wrong Resolution", "Flickering", "Color Issues"],
    "Peripheral Problems": ["Printer Issues", "Keyboard/Mouse", "Webcam", "Bluetooth"],
    "Browser Problems": ["Slow Loading", "Crashes", "Extensions", "Cache Issues"],
    "Software Problems": ["App Crashes", "Won't Install", "Licensing", "Compatibility"],
    "Security Problems": ["Malware", "Defender Off", "Firewall", "Suspicious Activity"],
    "Thermal Problems": ["Overheating", "Fan Noise", "Thermal Throttling"],
    "Battery Problems": ["Fast Drain", "Won't Charge", "Battery Health"],
    "Unknown Issues": ["General Investigation", "Recent Changes", "Intermittent Problems"],
}

# Repair risk levels
RISK_LEVELS = ("Low", "Medium", "High", "Critical")
