# Jalankan di laptop, di folder repo yang berisi credentials.json
import subprocess
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]

flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
creds = flow.run_local_server(port=0)  # buka browser untuk login
isi_token = creds.to_json()

with open("token.json", "w") as f:
    f.write(isi_token)

# kirim langsung ke GitHub Secrets
subprocess.run(
    ["gh", "secret", "set", "GOOGLE_TOKEN_JSON"],
    input=isi_token,
    text=True,
    check=True,
)

print("Selesai, secret GOOGLE_TOKEN_JSON sudah diperbarui.")