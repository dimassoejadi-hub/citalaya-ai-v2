from getpass import getpass
from pathlib import Path

root = Path(__file__).resolve().parent
env_path = root / ".env"

print("CITALAYA AI V2 — Secure OpenAI API setup")
print("Paste your OpenAI API key below. It will not be displayed or saved in chat.")
key = getpass("OpenAI API key: ").strip()

if not key:
    raise SystemExit("No key entered. Nothing was changed.")
if not key.startswith("sk-"):
    print("Warning: this does not look like a standard OpenAI secret key.")
if "\n" in key or "\r" in key:
    raise SystemExit("Invalid key format.")

# Preserve other environment entries, but replace the API key line.
lines = []
if env_path.exists():
    lines = [line for line in env_path.read_text(encoding="utf-8").splitlines()
             if not line.strip().startswith("OPENAI_API_KEY=")]
lines.append(f"OPENAI_API_KEY={key}")
env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
try:
    env_path.chmod(0o600)
except OSError:
    pass
print("\nAPI key saved locally to .env. It was not printed.")
print("Now run: python server.py")
