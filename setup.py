from setuptools import setup, find_packages

setup(
    name="instagram-audio-mcp",
    version="1.0.0",
    description="MCP server to download Instagram audio for Claude Desktop",
    author="YOUR NAME",
    packages=find_packages(),
    install_requires=[
        "mcp",
        "yt-dlp",
    ],
    python_requires=">=3.10",
)