# Instagram Audio MCP

An MCP server for Claude Desktop that downloads audio from Instagram reels and posts as MP3 files.

## What it does
Tell Claude: *"Download the audio from this Instagram link: [URL]"*  
Claude will download the audio and save it to `~/Downloads/InstagramAudio/`

## Requirements
- Python 3.10+
- Claude Desktop

## Installation

**1. Install directly from GitHub**
```bash
pip install git+https://github.com/YOUR_USERNAME/instagram-audio-mcp.git
```

**2. Find where it installed**
```bash
python -c "import sys; print(sys.prefix)"
```
Your `server.py` will be inside that folder.

**3. Add to Claude Desktop config**

Mac: `~/Library/Application Support/Claude/claude_desktop_config.json`  
Windows: `%APPDATA%\Claude\claude_desktop_config.json`
```json
{
  "mcpServers": {
    "instagram-audio": {
      "command": "python",
      "args": ["/full/path/to/server.py"]
    }
  }
}
```

**4. Restart Claude Desktop** — look for the 🔧 hammer icon

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Add to Claude Desktop config**

Open `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac)  
or `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
```json
{
  "mcpServers": {
    "instagram-audio": {
      "command": "python",
      "args": ["/full/path/to/server.py"]
    }
  }
}
```

**4. Restart Claude Desktop**

You should see the 🔧 hammer icon appear in the chat.

## Usage
Just tell Claude:
> "Download the audio from https://www.instagram.com/reel/XXXXX"

The MP3 will be saved to `~/Downloads/InstagramAudio/` with the creator's name in the filename.