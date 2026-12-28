"""Find the installed Studio build without checking user directories into Git."""
import os
from pathlib import Path
def studio_path():
    override=os.environ.get("FLIGHT16_STUDIO")
    if override:
        return Path(override)
    versions=Path(os.environ.get("LOCALAPPDATA",Path.home()/"AppData/Local"))/"Roblox/Versions"
    if not versions.is_dir():
        versions=Path.home()/"AppData/Local/Roblox/Versions"
    verified=versions/'version-f5b76192db064e09'
    if (verified/'StudioMCP.exe').is_file():
        return verified
    found=[p.parent for p in versions.glob('version-*/StudioMCP.exe')]
    return max(found,key=lambda path:(path/'StudioMCP.exe').stat().st_mtime,default=verified)
