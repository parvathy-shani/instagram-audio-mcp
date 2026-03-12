# 1. Import the MCP library pieces you need
import asyncio
import subprocess
import os
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types
from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive

# 2. Create the server and give it a name
app = Server("instagram-audio")

# 3. Set where downloads will be saved
DOWNLOAD_DIR = os.path.expanduser("~/Downloads/InstagramAudio")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# 4. Path to credentials.json
CREDENTIALS_PATH = os.path.join(os.path.dirname(__file__), "credentials.json")
MYCREDS_PATH = os.path.join(os.path.dirname(__file__), "mycreds.txt")

def upload_to_drive(filepath):
    gauth = GoogleAuth()
    gauth.settings['client_config_file'] = CREDENTIALS_PATH

    if os.path.exists(MYCREDS_PATH):
        gauth.LoadCredentialsFile(MYCREDS_PATH)
        if gauth.credentials is None or gauth.access_token_expired:
            gauth.LocalWebserverAuth()
            gauth.SaveCredentialsFile(MYCREDS_PATH)
    else:
        gauth.LocalWebserverAuth()
        gauth.SaveCredentialsFile(MYCREDS_PATH)

    drive = GoogleDrive(gauth)

    folder_list = drive.ListFile({
        'q': "title='Instagram Audios' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    }).GetList()

    if folder_list:
        folder_id = folder_list[0]['id']
    else:
        folder = drive.CreateFile({
            'title': 'Instagram Audios',
            'mimeType': 'application/vnd.google-apps.folder'
        })
        folder.Upload()
        folder_id = folder['id']

    filename = os.path.basename(filepath)
    file_obj = drive.CreateFile({
        'title': filename,
        'parents': [{'id': folder_id}]
    })
    file_obj.SetContentFile(filepath)
    file_obj.Upload()

    return f"https://drive.google.com/drive/folders/{folder_id}"

# 5. Tell Claude what tools exist
@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="download_instagram_audio",
            description="Download audio from an Instagram reel or post as MP3 and upload to Google Drive",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The Instagram post or reel URL"
                    }
                },
                "required": ["url"]
            }
        ),
        types.Tool(
            name="list_downloaded_audios",
            description="List all audio files already downloaded to the local folder",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]

# 6. Define what happens when Claude calls the tool
@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:

    # --- TOOL 1: Download + Upload ---
    if name == "download_instagram_audio":
        url = arguments["url"]

        cmd = [
            "/Users/paru/Projects/instagram-audio-mcp/.venv/bin/yt-dlp",
            "--extract-audio",
            "--audio-format", "mp3",
            "--audio-quality", "0",
            "--output", f"{DOWNLOAD_DIR}/%(uploader)s - %(title)s.%(ext)s",
            "--print", "after_move:filepath",
            url
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0:
            # Get filepath reliably
            output_lines = [line.strip() for line in result.stdout.strip().split("\n") if line.strip()]
            filepath = output_lines[-1]

            # Fallback: find newest mp3 if path doesn't exist
            if not os.path.exists(filepath):
                files = sorted(
                    [os.path.join(DOWNLOAD_DIR, f) for f in os.listdir(DOWNLOAD_DIR) if f.endswith(".mp3")],
                    key=os.path.getmtime
                )
                filepath = files[-1] if files else None

            if not filepath:
                return [types.TextContent(
                    type="text",
                    text="❌ File not found after download."
                )]

            # Try uploading to Google Drive
            try:
                drive_link = upload_to_drive(filepath)
                return [types.TextContent(
                    type="text",
                    text=(
                        f"✅ Downloaded & Uploaded!\n"
                        f"📁 Local file: {filepath}\n"
                        f"☁️  Google Drive folder: {drive_link}\n\n"
                        f"Open VLC on your phone → Network → Google Drive → Instagram Audios 🎧"
                    )
                )]
            except Exception as e:
                return [types.TextContent(
                    type="text",
                    text=(
                        f"✅ Downloaded successfully!\n"
                        f"📁 Local file: {filepath}\n\n"
                        f"⚠️  Google Drive upload failed: {str(e)}\n"
                        f"Run the auth script in your terminal first:\n"
                        f"python -c \"from pydrive2.auth import GoogleAuth; g=GoogleAuth(); g.LocalWebserverAuth(); g.SaveCredentialsFile('mycreds.txt')\""
                    )
                )]
        else:
            return [types.TextContent(
                type="text",
                text=f"❌ Download failed:\n{result.stderr}"
            )]

    # --- TOOL 2: List downloaded files ---
    elif name == "list_downloaded_audios":
        try:
            files = [f for f in os.listdir(DOWNLOAD_DIR) if f.endswith(".mp3")]
            if not files:
                return [types.TextContent(
                    type="text",
                    text="📂 No audio files downloaded yet."
                )]
            file_list = "\n".join([f"🎵 {f}" for f in sorted(files)])
            return [types.TextContent(
                type="text",
                text=f"📂 Downloaded audios ({len(files)} files):\n\n{file_list}"
            )]
        except Exception as e:
            return [types.TextContent(
                type="text",
                text=f"❌ Could not list files: {str(e)}"
            )]

# 7. Start the server
async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())