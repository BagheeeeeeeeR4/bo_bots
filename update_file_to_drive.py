from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive
import os
import time

# === CONFIGURATION ===
TARGET_FILE = os.path.join(os.path.expanduser("~"), r"@path")
FILE_NAME = os.path.basename(TARGET_FILE)

# === GOOGLE DRIVE AUTHENTICATION ===
gauth = GoogleAuth()

# Use your downloaded client JSON
CLIENT_JSON = os.path.join(os.path.expanduser("~"), r"@GoogleAPI.json")
gauth.LoadClientConfigFile(CLIENT_JSON)

# Credentials file path
CRED_FILE = os.path.join(os.path.dirname(CLIENT_JSON), "mycreds.txt")

# Try to load existing credentials
gauth.LoadCredentialsFile(CRED_FILE)

# Request offline access if no credentials exist
if gauth.credentials is None:
    print("🔐 No stored credentials found — opening browser to authenticate...")
    # get_refresh_token=True ensures we get a refresh token
    gauth.LocalWebserverAuth()
elif gauth.access_token_expired:
    print("♻️ Refreshing expired credentials...")
    gauth.Refresh()
else:
    gauth.Authorize()

# Save credentials to file for future runs
gauth.SaveCredentialsFile(CRED_FILE)

drive = GoogleDrive(gauth)

# === FUNCTION TO UPLOAD / UPDATE THE FILE ===
def upload_to_drive(file_path):
    if not os.path.exists(file_path):
        print("❌ File not found, skipping upload.")
        return

    print(f"📤 Uploading {FILE_NAME} to Google Drive...")

    # Check if the file already exists on Drive
    file_list = drive.ListFile({'q': f"title='{FILE_NAME}' and trashed=false"}).GetList()

    if file_list:
        file = file_list[0]
        file.SetContentFile(file_path)
        file.Upload()
        print(f"✅ Updated file on Drive: {FILE_NAME}")
    else:
        new_file = drive.CreateFile({'title': FILE_NAME})
        new_file.SetContentFile(file_path)
        new_file.Upload()
        print(f"☁️ Uploaded new file: {FILE_NAME}")

# === WATCHDOG EVENT HANDLER ===
class TargetFileHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if os.path.abspath(event.src_path) == os.path.abspath(TARGET_FILE):
            upload_to_drive(TARGET_FILE)

# === START WATCHING ===
observer = Observer()
event_handler = TargetFileHandler()
observer.schedule(event_handler, os.path.dirname(TARGET_FILE), recursive=False)
observer.start()

print(f"👀 Watching for changes in: {TARGET_FILE}")

try:
    while True:
        time.sleep(2)
except KeyboardInterrupt:
    observer.stop()

observer.join()
