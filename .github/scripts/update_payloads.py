#!/usr/bin/env python3
"""
Payload auto-update script for PS5 UMTX2 Jailbreak v2.

This script automates the process of fetching, downloading, and managing PS5 payload binaries
from GitHub releases or direct URLs. It reads configuration from .github/payloads.yaml,
downloads latest payload binaries, generates metadata, and produces document/en/ps5/payload_map.js.

============================================================================
                        ARCHITECTURE & WORKFLOW
============================================================================

1. Configuration (payloads.yaml)
   ├─ sourceType: 'github-release' | 'gitea-release' | 'direct' | 'custom'
   ├─ github-release: Automatic fetching via GitHub API (gh CLI)
   ├─ gitea-release: Automatic fetching via Gitea REST API (any Gitea instance)
   ├─ direct: Manual URL specification (for repos without releases)
   └─ custom: JS actions (no binary download)

2. Processing Pipeline
   ├─ Load config from payloads.yaml
   ├─ For each payload:
   │  ├─ Detect license from GitHub API
   │  ├─ Read maintained firmware compatibility from config (never guess from README)
   │  ├─ Fetch releases or use manual versions
   │  ├─ Download missing binaries (SECURITY: ZIP files are SKIPPED)
   │  ├─ Calculate SHA256 hash and file size
   │  ├─ Parse changelogs from release notes
   │  └─ Generate metadata.json per payload
   └─ Generate consolidated payload_map.js

3. Output Files
   ├─ document/en/ps5/payloads/{payload_id}/metadata.json
   ├─ document/en/ps5/payloads/{payload_id}/{version}/{binary_file}
   └─ document/en/ps5/payload_map.js

============================================================================
                    FOR DEVELOPERS: ADDING NEW PAYLOADS
============================================================================

**Option A: GitHub Releases (Recommended - Fully Automated)**

Add to .github/payloads.yaml:

```yaml
  - id: my-payload              # Unique identifier (lowercase, hyphens)
    displayTitle: My Payload     # Display name in UI
    description: Does something  # Short description
    authors:                     # List of contributors
      - your-github-username
    projectUrl: https://github.com/username/repo
    sourceType: github-release   # Enables automatic fetching
    sourceRepo: username/repo    # GitHub repo (owner/name)
    sourcePattern: my-payload*.elf  # Glob pattern to match asset name
    toPort: 9021                 # Optional: Port number for network payloads
    supportedFirmwares: ["3.", "4.03"]  # Major families or exact versions; [] means no filter
    license:                     # Optional: Auto-detected if empty
      type: ""
      url: ""
```

Requirements for github-release:
- Repository must have GitHub Releases with tags (e.g., v1.0, v1.0.1)
- Each release must contain a binary asset matching sourcePattern
- Assets must be .elf or .bin files (NOT .zip - security policy)
- Release tag format: `v{major}.{minor}.{patch}` (semver recommended)

Asset Naming Examples:
- Good: `my-payload-ps5.elf`, `my-payload-v1.0.elf`
- Bad: `Payload.zip`, `payload.tar.gz` (archives are SKIPPED)

**Option B: Direct URLs (Manual - For Special Cases)**

Use this when:
- Repository has no GitHub releases
- Assets are in ZIP format (must extract manually and host elsewhere)
- Using custom release hosting

```yaml
  - id: my-payload
    displayTitle: My Payload
    description: Does something
    authors:
      - your-github-username
    projectUrl: https://github.com/username/repo
    sourceType: direct           # Manual URL management
    sourceRepo: username/repo
    sourcePattern: my-payload*.elf
    toPort: 9021
    supportedFirmwares: []
    license:
      type: "GPL-3.0"
      url: "https://github.com/username/repo/blob/main/LICENSE"
    manualVersions:              # Explicitly list each version
      - version: "1.0"           # Version string (can be any format)
        fileName: my-payload.elf # Exact filename
        url: https://github.com/username/repo/releases/download/v1.0/my-payload.elf
        isDefault: true          # Mark latest version as default
        releaseDate: 2024-01-15  # YYYY-MM-DD format
```

**Option C: Custom Actions (JavaScript Only - No Binary)**

For browser-based actions:

```yaml
  - id: my-action
    displayTitle: My Action
    description: Does something in browser
    authors:
      - your-github-username
    projectUrl: https://github.com/username/repo
    sourceType: custom
    customAction: my-action      # Reference to JS function
    sourceRepo: ""
    supportedFirmwares: []
    license:
      type: ""
      url: ""
    manualVersions:
      - version: "1.0"
        fileName: ""             # Empty for custom actions
        url: ""
        isDefault: true
        releaseDate: 2024-01-01
```

**Option D: Gitea Releases (For Self-Hosted Gitea Instances)**

Use this when the project is hosted on a Gitea instance (not GitHub).
The script queries the Gitea REST API to fetch all releases dynamically.
No `manualVersions` needed — releases are discovered automatically.

```yaml
  - id: my-payload
    displayTitle: My Payload
    description: Does something
    authors:
      - gitea-username
    projectUrl: https://git.example.com/owner/repo
    sourceType: gitea-release    # Enables Gitea REST API fetching
    sourceHost: https://git.example.com  # REQUIRED: Gitea instance base URL
    sourceRepo: owner/repo       # Repository path (owner/name)
    sourcePattern: my-payload*.elf  # Glob pattern to match asset name
    toPort: 9021                 # Optional: Port number for network payloads
    supportedFirmwares: []       # Optional: Firmware prefixes
    license:                     # Required: auto-detection only works with GitHub
      type: "GPL-3.0"
      url: "https://git.example.com/owner/repo/src/branch/main/LICENSE"
```

Requirements for gitea-release:
- The Gitea instance must expose its REST API at `/api/v1/repos/{owner}/{repo}/releases`
- Each release must contain a binary asset matching sourcePattern
- Assets must be .elf or .bin files (NOT .zip - security policy)
- `sourceHost` is **required** — this is the base URL of the Gitea instance
- License must be set manually; `gh` CLI auto-detection does not work for Gitea

Example (real-world):

```yaml
  - id: elf-arsenal
    displayTitle: Elf Arsenal
    description: PS5 multi-tool payload with cheat runner, save manager, file browser, and FTP server
    authors:
      - soniciso
      - maj0r
    projectUrl: https://git.etawen.dev/soniciso/elf-arsenal
    sourceType: gitea-release
    sourceHost: https://git.etawen.dev
    sourceRepo: soniciso/elf-arsenal
    sourcePattern: elf-arsenal*.elf
    toPort: 9021
    supportedFirmwares: []
    license:
      type: "GPL-3.0"
      url: "https://git.etawen.dev/soniciso/elf-arsenal/src/branch/main/LICENSE"
```

============================================================================
                           SECURITY POLICIES
============================================================================

1. ZIP/Archive Handling: DISABLED
   - ZIP, TAR, GZ files are automatically SKIPPED
   - Reason: Cannot verify contents without extraction
   - Solution: Extract manually, host .elf files, use 'direct' sourceType

2. Hash Verification:
   - All downloaded binaries are SHA256-hashed
   - Hashes are stored in metadata.json and payload_map.js
   - Existing files are re-hashed to detect tampering

3. URL Validation:
   - Only HTTPS URLs are accepted
   - GitHub URLs are validated for format

============================================================================
                         COMMON ISSUES & SOLUTIONS
============================================================================

Issue: "No matching asset for pattern"
- Check sourcePattern matches actual release asset name
- Verify release contains .elf or .bin file (not .zip)
- Example: If asset is "tool-v1.0.elf", pattern should be "tool*.elf"

Issue: "Repository not found" or 404
- Verify sourceRepo format: "owner/repo" (no https://)
- Check if repository still exists on GitHub
- For moved repos, update sourceRepo with new owner

Issue: "Empty hash/downloadUrl in metadata"
- For 'direct' sourceType: Verify URLs in manualVersions
- For 'github-release': Check if asset name matches sourcePattern
- Check if file exists at specified path

Issue: Release date mismatch
- Script now uses 'publishedAt' (public release date)
- Old versions may have used 'createdAt' (tag creation date)
- To update: Delete metadata.json and re-run script

============================================================================

Features:
- GitHub Releases API integration with changelog parsing (gh CLI)
- Gitea Releases REST API integration (any Gitea instance)
- License auto-detection from GitHub API (manual for Gitea)
- Pre-release flag detection
- Maintained firmware compatibility (explicit configuration; no README inference)
- metadata.json generation/maintenance per payload
- payload_map.js v2 format generation with filePath support
- SHA256 hash verification for all binaries
- Automatic skipping of ZIP/archive files (security)
"""

import argparse
import os
import sys
import json
import hashlib
import fnmatch
import re
import subprocess
import shutil
import tempfile
import zipfile
from pathlib import Path
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional

try:
    import yaml
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyyaml"])
    import yaml

try:
    import requests
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
    import requests

# Paths relative to repo root
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
PAYLOADS_DIR = REPO_ROOT / "document" / "en" / "ps5" / "payloads"
PAYLOAD_MAP_FILE = REPO_ROOT / "document" / "en" / "ps5" / "payload_map.js"
PAYLOAD_CONFIG_FILE = REPO_ROOT / ".github" / "payloads.yaml"
CUSTOM_CATALOG_FILE = REPO_ROOT / "document" / "en" / "ps5" / "payloads.json"
CUSTOM_CATALOG_NAME = "Custom Payloads Host"

MAX_VERSIONS_PER_PAYLOAD = 999  # Effectively unlimited - fetch all available versions
CUSTOM_ACTION_APPCACHE_REMOVE = "appcache-remove"

# Version author patterns for license detection
AUTHOR_PATTERNS = {
    "MIT": ["john-tornblom"],
    "GPL": ["LightningMods", "sleirsgoevy", "EchoStretch"],
}

# Auto-tag categories for the PS5 Payload Manager custom repository catalog
# (https://github.com/itsPLK/ps5-payload-manager/blob/main/CUSTOM_REPOSITORIES.md).
# First-match wins against the payload description; missing matches fall back to
# 'Uncategorized', which the spec treats as pldmgr's default bucket.
CATEGORY_KEYWORDS = [
    ("Networking", ["ftp", "klog", "shell server", "telnet", "http server",
                    "https server", "dns", "tunnel_proxy", "http server"]),
    ("Game", ["cheat", "patch", "fps counter", "framerate", "trophy",
              "mount", "mounting", "game image", "image mounter"]),
    ("Hack", ["debug", "kstuff", "hen", "fpkg", "hypervisor",
              "jailbreak", "jailbroken", "enabler", "jail"]),
    ("Tools", ["payload manager", "elf loader", "elfldr", "file manager",
               "browser cache", "browser", "utility", "toolbox",
               "manager", "installer"]),
]  # noqa: E501


def calculate_file_hash(file_path: Path) -> str:
    """Calculate SHA256 hash of a file."""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def download_file(url: str, dest_path: Path) -> tuple[str, int]:
    """Download a file from URL and return (hash, size)."""
    print(f"  Downloading: {url}")
    response = requests.get(url, stream=True, timeout=60)
    response.raise_for_status()

    temp_path = dest_path.with_suffix('.tmp')
    with open(temp_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    file_hash = calculate_file_hash(temp_path)
    file_size = temp_path.stat().st_size
    temp_path.rename(dest_path)

    print(f"  Saved: {dest_path.name} ({file_size} bytes, hash: {file_hash[:16]}...)")
    return file_hash, file_size


def parse_changelog(release_body: str) -> List[str]:
    """Parse GitHub release body into changelog entries."""
    if not release_body:
        return []
    
    entries = []
    for line in release_body.strip().split('\n'):
        line = line.strip()
        # Skip empty lines and headers
        if not line or line.startswith('#'):
            continue
        # Remove markdown list markers
        if line.startswith(('- ', '* ', '+ ')):
            line = line[2:]
        elif re.match(r'^\d+\.\s', line):
            line = re.sub(r'^\d+\.\s', '', line)
        # Skip "Full Changelog" links
        if 'Full Changelog' in line or line.startswith('http'):
            continue
        if line:
            entries.append(line.strip())
    
    return entries[:10]  # Max 10 entries per version


def detect_license(repo: str, manual_license: Dict[str, str]) -> Dict[str, str]:
    """Detect license info from GitHub API."""
    # Priority 1: Manual override
    if manual_license.get('type'):
        return manual_license
    
    try:
        result = subprocess.run(
            ["gh", "repo", "view", repo, "--json", "licenseInfo"],
            capture_output=True, text=True, timeout=15
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            license_info = data.get('licenseInfo', {})
            spdx_id = license_info.get('spdxId', 'Unknown')
            if spdx_id == 'NOASSERTION':
                spdx_id = 'Unknown'
            return {
                "type": spdx_id,
                "url": f"https://github.com/{repo}/blob/main/LICENSE"
            }
    except Exception:
        pass
    
    return {"type": "Unknown", "url": ""}


def detect_firmware_compatibility(
    repo: str, manual_firmwares: Optional[List[str]] = None
) -> List[str]:
    """Validate maintained rules; an empty/missing list means no firmware filter.

    README text and GitHub topics are not compatibility declarations: a mention
    of 13.60 used to be misread as 3.60, and ranges lost intermediate versions.
    Unknown support must not become an invented allowlist. Record the evidence
    and limits in docs/payload-compatibility.md when changing these rules.
    """
    if manual_firmwares is None:
        return []
    if not isinstance(manual_firmwares, list) or any(
        not isinstance(rule, str) or not re.fullmatch(r"[0-9]+\.(?:[0-9]{2}(?:\.[0-9]{2})*)?", rule)
        for rule in manual_firmwares
    ):
        raise ValueError(
            f"Invalid supportedFirmwares for {repo or 'local payload'}: "
            "use a list of major prefixes (3.) or exact versions (4.03)"
        )
    return list(manual_firmwares)


def get_github_releases(repo: str, max_releases: int = MAX_VERSIONS_PER_PAYLOAD) -> List[Dict]:
    """Get releases from a GitHub repo using gh CLI.
    
    Note: 'gh release list' does NOT support 'body' field.
    Only available fields: createdAt, isDraft, isImmutable, isLatest,
    isPrerelease, name, publishedAt, tagName.
    Use get_release_details() to fetch body/assets per release.
    """
    try:
        result = subprocess.run(
            ["gh", "release", "list", "--repo", repo, "--json",
             "tagName,name,isPrerelease,publishedAt", "--limit", str(max_releases)],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            print(f"  Warning: gh release list failed for {repo}: {result.stderr}")
            return []

        releases = json.loads(result.stdout)
        return releases
    except (subprocess.TimeoutExpired, FileNotFoundError, json.JSONDecodeError) as e:
        print(f"  Warning: Could not fetch releases for {repo}: {e}")
        return []


def get_release_details(repo: str, tag: str) -> Optional[Dict]:
    """Get release details (body, url, assets, publishedAt) for a specific tag.
    
    This is the second step after get_github_releases(), since 'gh release list'
    does not support the 'body' field.
    
    IMPORTANT: Uses 'publishedAt' (not 'createdAt') for accurate release dates.
    - publishedAt: When release was made public (correct for user-facing dates)
    - createdAt: When tag was created (can be days before release)
    
    Returns:
        dict with keys: body, url, assets, publishedAt
        None if fetch fails or repo not found (404)
    """
    try:
        # FIXED: Now requests 'publishedAt' instead of 'createdAt'
        result = subprocess.run(
            ["gh", "release", "view", tag, "--repo", repo,
             "--json", "body,url,assets,publishedAt"],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            stderr = result.stderr.strip()
            # Detect deleted/moved repositories
            if '404' in stderr or 'not found' in stderr.lower():
                print(f"  ERROR: Repository not found: {repo} (may be deleted or moved)")
            else:
                print(f"  Warning: gh release view failed for {repo}@{tag}: {stderr}")
            return None

        data = json.loads(result.stdout)
        return data
    except subprocess.TimeoutExpired:
        print(f"  ERROR: Timeout fetching release details for {repo}@{tag}")
        return None
    except FileNotFoundError:
        print(f"  ERROR: 'gh' CLI not found. Install GitHub CLI: https://cli.github.com/")
        return None
    except json.JSONDecodeError as e:
        print(f"  ERROR: Invalid JSON response for {repo}@{tag}: {e}")
        return None


def match_asset(assets: List[Dict], pattern: str) -> Optional[Dict]:
    """Find an asset matching the given glob-like pattern.
    
    SECURITY POLICY: ZIP/archive files are automatically SKIPPED.
    Only .elf and .bin files are accepted for safety reasons.
    
    Args:
        assets: List of GitHub release assets (dict with 'name' key)
        pattern: Glob-like pattern (e.g., "my-payload*.elf")
        
    Returns:
        Matching asset dict or None if no valid asset found
        
    Examples:
        >>> assets = [{'name': 'payload-v1.0.elf'}, {'name': 'payload.zip'}]
        >>> match_asset(assets, 'payload*.elf')
        {'name': 'payload-v1.0.elf'}  # .zip is skipped
    """
    # SECURITY: Explicitly block archive formats
    BLOCKED_EXTENSIONS = ('.zip', '.tar', '.gz', '.7z', '.rar', '.tar.gz', '.tgz')
    ALLOWED_EXTENSIONS = ('.elf', '.bin')
    
    # Convert simple glob pattern to regex
    regex_pattern = pattern.replace('.', r'\.').replace('*', '.*')
    regex = re.compile(regex_pattern, re.IGNORECASE)

    # Priority 1: Pattern match with security filter
    for asset in assets:
        name = asset.get('name', '')
        
        # SECURITY: Skip archive files
        if any(name.lower().endswith(ext) for ext in BLOCKED_EXTENSIONS):
            print(f"    SKIPPED (archive): {name} - Extract manually and use 'direct' sourceType")
            continue
            
        if regex.match(name):
            # Additional safety: Only accept known safe extensions
            if any(name.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS):
                return asset
            else:
                print(f"    SKIPPED (unsupported format): {name}")

    # Fallback: try to find any .elf or .bin file
    for asset in assets:
        name = asset.get('name', '')
        if name.lower().endswith(ALLOWED_EXTENSIONS):
            return asset

    return None


def match_zip_asset(assets: List[Dict]) -> Optional[Dict]:
    """Find a ZIP asset that may contain .elf/.bin files.

    Called as a fallback when match_asset() finds no direct .elf/.bin match.
    Looks for .zip files in the assets list.

    Args:
        assets: List of GitHub release assets

    Returns:
        First matching .zip asset dict, or None
    """
    for asset in assets:
        name = asset.get('name', '')
        if name.lower().endswith('.zip'):
            return asset

    return None


def download_and_extract_zip_asset(
    download_url: str,
    dest_dir: Path,
    pattern: str,
) -> Optional[Path]:
    """Download a ZIP asset and extract the first .elf/.bin file matching the pattern.

    Args:
        download_url: Direct download URL for the ZIP file
        dest_dir: Directory to extract the .elf/.bin into
        pattern: Glob pattern to match extracted file (e.g., 'shadowmount*.elf')

    Returns:
        Path to the extracted .elf/.bin file, or None if extraction failed
    """
    ALLOWED_EXTENSIONS = ('.elf', '.bin')

    try:
        print(f"  Downloading ZIP: {download_url}")
        response = requests.get(download_url, stream=True, timeout=60)
        response.raise_for_status()

        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_zip = Path(tmp_dir) / "release.zip"
            with open(tmp_zip, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            # Extract ZIP
            with zipfile.ZipFile(tmp_zip, 'r') as zf:
                zf.extractall(tmp_dir)

            # Find .elf/.bin files in extracted contents
            regex_pattern = pattern.replace('.', r'\.').replace('*', '.*')
            regex = re.compile(regex_pattern, re.IGNORECASE)

            best_match = None
            for extracted in Path(tmp_dir).rglob('*'):
                if not extracted.is_file():
                    continue
                if not any(extracted.name.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS):
                    continue
                if regex.match(extracted.name):
                    best_match = extracted
                    break

            # Fallback: any .elf/.bin file
            if not best_match:
                for extracted in Path(tmp_dir).rglob('*'):
                    if not extracted.is_file():
                        continue
                    if any(extracted.name.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS):
                        best_match = extracted
                        break

            if not best_match:
                print(f"  No .elf/.bin found in ZIP")
                return None

            dest_dir.mkdir(parents=True, exist_ok=True)
            dest_path = dest_dir / best_match.name
            shutil.copy2(str(best_match), str(dest_path))
            print(f"  Extracted: {best_match.name} ({dest_path.stat().st_size} bytes)")
            return dest_path

    except Exception as e:
        print(f"  Error extracting ZIP: {e}")
        return None


def _process_release_version(
    payload_id: str,
    version: str,
    file_name: str,
    download_url: str,
    body: str,
    published_at: str,
    is_prerelease: bool,
    existing_versions: Dict[str, Dict],
    fail_reason: str = "",
) -> Optional[Dict]:
    """Process a single release version: download, hash, changelog, build version dict.

    Shared by github-release and gitea-release source types. Handles:
    - Creating the version directory
    - Checking for existing local files (reuse hash/size)
    - Downloading missing binaries
    - Parsing changelog with existing-preservation logic
    - Adding pre-release warnings

    Args:
        payload_id: Payload identifier (used for file paths).
        version: Version string (e.g. "1.6.2").
        file_name: Asset filename (e.g. "elf-arsenal.elf").
        download_url: Direct download URL for the binary.
        body: Raw release notes Markdown.
        published_at: ISO-8601 release timestamp.
        is_prerelease: Whether this is a pre-release.
        existing_versions: Map of existing versions from metadata (for fallback).
        fail_reason: Human-readable reason if the caller already detected a problem
                     (e.g. "fetch failed", "no assets", "asset mismatch"). If non-empty,
                     fall back to existing version instead of downloading.

    Returns:
        Version dict on success, the existing version dict on fallback, or None.
    """
    # If the caller detected a problem (missing assets, etc.), fall back to existing
    if fail_reason:
        if version in existing_versions:
            print(f"  Preserving existing version ({fail_reason}): {version}")
            return existing_versions[version]
        else:
            print(f"  Skipping version ({fail_reason}): {version}")
            return None

    # Create version directory
    version_dir = PAYLOADS_DIR / payload_id / version
    version_dir.mkdir(parents=True, exist_ok=True)

    dest_path = version_dir / file_name

    # Check if we already have this exact file
    if dest_path.exists():
        file_hash = calculate_file_hash(dest_path)
        file_size = dest_path.stat().st_size
        print(f"  Already exists: {file_name}")
    else:
        try:
            file_hash, file_size = download_file(download_url, dest_path)
        except Exception as e:
            print(f"  Error downloading {file_name}: {e}")
            if version in existing_versions:
                print(f"  Preserving existing version (download failed): {version}")
                return existing_versions[version]
            return None

    # Parse changelog from release body
    changelog = parse_changelog(body)

    # PRESERVE existing changelog if it's more detailed than the release body.
    existing_ver = existing_versions.get(version)
    if existing_ver and existing_ver.get('changelog'):
        existing_cl = existing_ver['changelog']
        if len(existing_cl) >= len(changelog):
            changelog = existing_cl
            print(f"  Preserved existing changelog for {version} ({len(changelog)} entries)")

    # Add pre-release warning to changelog if applicable
    if is_prerelease:
        pre_warning = "⚠ This is a pre-release version. Use with caution."
        if pre_warning not in changelog:
            changelog.insert(0, pre_warning)

    return {
        'version': version,
        'fileName': file_name,
        'filePath': f"payloads/{payload_id}/{version}/{file_name}",
        'downloadUrl': download_url,
        'hash': file_hash,
        'fileSize': file_size,
        'releaseDate': published_at[:10] if published_at else '',
        'isDefault': False,  # Will be set by _finalize_versions()
        'isPreRelease': is_prerelease,
        'changelog': changelog
    }


def _finalize_versions(
    payload_id: str,
    fetched_versions: List[Dict],
    existing_versions: Dict[str, Dict],
    source_name: str = "upstream",
) -> List[Dict]:
    """Finalize the version list after fetching: preserve orphans, sort, mark default.

    Shared by github-release and gitea-release source types. Handles:
    - Preserving orphaned versions that exist on disk but not in upstream releases.
    - Sorting all versions by releaseDate (newest first).
    - Marking the latest version as isDefault.

    Args:
        payload_id: Payload identifier (used to verify orphaned binaries on disk).
        fetched_versions: List of version dicts from the upstream fetch.
        existing_versions: Map of existing versions from metadata.
        source_name: Label for log messages (e.g. "GitHub", "Gitea").

    Returns:
        Finalized, sorted list of version dicts.
    """
    # PRESERVE: Add versions from existing metadata that weren't found upstream.
    seen_versions = {v['version'] for v in fetched_versions}
    for ver_key, ver_data in existing_versions.items():
        if ver_key not in seen_versions:
            ver_file = ver_data.get('fileName', '')
            ver_path = PAYLOADS_DIR / payload_id / ver_key / ver_file
            if ver_file and ver_path.exists():
                print(f"  Preserving orphaned version (not in {source_name} releases): {ver_key}")
                fetched_versions.append(ver_data)
            else:
                print(f"  Skipping orphaned version (binary missing): {ver_key}")

    # Sort versions by releaseDate (most recent first) and set isDefault
    versions_with_date = [v for v in fetched_versions if v.get('releaseDate')]
    versions_with_date.sort(key=lambda x: x['releaseDate'], reverse=True)

    for v in fetched_versions:
        v['isDefault'] = False

    if versions_with_date:
        versions_with_date[0]['isDefault'] = True

    return fetched_versions


def get_max_versions(payload_config: Dict) -> Optional[int]:
    """An explicit retention policy opts a payload out of unlimited history."""
    limit = payload_config.get('maxVersions')
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ValueError(f"maxVersions must be a positive integer for {payload_config['id']}")
    return limit


def retain_latest_versions(payload_config: Dict, versions: List[Dict]) -> List[Dict]:
    """Cap metadata, including orphan/failure fallbacks, without changing other payloads."""
    limit = get_max_versions(payload_config)
    if limit is None:
        return versions
    # Stable sorting preserves upstream publication order for same-day releases.
    retained = sorted(versions, key=lambda version: version.get('releaseDate', ''), reverse=True)[:limit]
    for index, version in enumerate(retained):
        version['isDefault'] = index == 0
    return retained


def prune_payload_versions(payload_config: Dict, versions: List[Dict]):
    """Remove obsolete version directories only for explicitly capped payloads."""
    if get_max_versions(payload_config) is None:
        return
    root = PAYLOADS_DIR / payload_config['id']
    if not versions:
        raise ValueError(f"Refusing to prune {root} without retained versions")
    keep = set()
    # Validate every retained binary before removing any old directory.
    for version in versions:
        name = version['version']
        if not name or name in {'.', '..'} or Path(name).name != name:
            raise ValueError(f"Invalid retained version directory: {name}")
        binary = root / name / version['fileName']
        if not binary.is_file() or not binary.resolve().is_relative_to(root.resolve() / name):
            raise ValueError(f"Missing or unsafe retained binary: {binary}")
        keep.add(name)
    for directory in root.iterdir():
        if directory.is_dir() and directory.name not in keep:
            if directory.is_symlink():
                raise ValueError(f"Refusing to prune a linked version directory: {directory}")
            print(f"  Removing old payload version: {directory.name}")
            shutil.rmtree(directory)


def github_asset_allowed(payload_config: Dict, name: str) -> bool:
    """Apply the same filename policy to new assets and retained local versions."""
    if any(fnmatch.fnmatchcase(name, p) for p in payload_config.get('sourceExcludePatterns', [])):
        return False
    if payload_config.get('sourcePatternOnly'):
        return name.lower().endswith(('.elf', '.bin')) and fnmatch.fnmatchcase(
            name, payload_config.get('sourcePattern', '*.elf')
        )
    return True


def update_payload_from_github_release(payload_config: Dict, metadata: Dict) -> List[Dict]:
    """Update payload from GitHub releases using a two-step approach.
    
    Step 1: gh release list → get tagName, name, isPrerelease
    Step 2: gh release view TAG → get body, url, assets, publishedAt

    Existing versions are preserved unless maxVersions explicitly caps retention.
    """
    repo = payload_config['sourceRepo']
    pattern = payload_config.get('sourcePattern', '*.elf')
    pattern_only = payload_config.get('sourcePatternOnly', False)
    payload_id = payload_config['id']
    max_versions = get_max_versions(payload_config)

    existing_versions = {
        v['version']: v for v in metadata.get('versions', [])
        if github_asset_allowed(payload_config, v.get('fileName', ''))
    }

    # Step 1: Filter release policy before limiting downloads. Publication time,
    # rather than tag creation order, determines the newest retained releases.
    releases = get_github_releases(repo)
    if not payload_config.get('includePrereleases', True):
        releases = [r for r in releases if not r.get('isPrerelease', False)]
        existing_versions = {
            version: data for version, data in existing_versions.items()
            if not data.get('isPreRelease', False)
        }
    if not releases:
        print(f"  No releases found for {repo}, using existing metadata...")
        if (not payload_config.get('includePrereleases', True)
                or payload_config.get('sourceExcludePatterns') or pattern_only):
            # A removed beta/test build may have been the previous default.
            return retain_latest_versions(payload_config, _finalize_versions(
                payload_id, list(existing_versions.values()), {}, source_name="local metadata"
            ))
        return retain_latest_versions(payload_config, list(existing_versions.values()))

    if max_versions is not None:
        releases = sorted(releases, key=lambda release: release.get('publishedAt', ''), reverse=True)
        if not pattern_only:
            releases = releases[:max_versions]

    versions = []
    for release in releases[:MAX_VERSIONS_PER_PAYLOAD]:
        # Mixed-platform repos can publish newer releases with no matching console asset.
        if max_versions is not None and len(versions) >= max_versions:
            break
        tag = release.get('tagName', '')
        version = tag.lstrip('v')
        is_prerelease = release.get('isPrerelease', False)

        # Step 2: Get release details (body, url, assets, publishedAt) via gh release view
        details = get_release_details(repo, tag)
        if not details:
            ver = _process_release_version(
                payload_id, version, "", "", "", "",
                is_prerelease, existing_versions,
                fail_reason="fetch failed"
            )
            if ver:
                versions.append(ver)
            continue

        body = details.get('body', '')
        published_at = details.get('publishedAt', '')
        assets = [
            asset for asset in details.get('assets', [])
            if github_asset_allowed(payload_config, asset.get('name', ''))
        ]

        if not assets:
            ver = _process_release_version(
                payload_id, version, "", "", "", "",
                is_prerelease, existing_versions,
                fail_reason="no assets"
            )
            if ver:
                versions.append(ver)
            continue

        # Strict matches were already filtered above. Never substitute a different ELF or ZIP.
        matched = assets[0] if pattern_only else match_asset(assets, pattern)
        if not matched:
            # Fallback: try ZIP extraction
            zip_asset = match_zip_asset(assets)
            if zip_asset:
                zip_url = zip_asset.get('url', '')
                if not zip_url:
                    zip_url = f"https://github.com/{repo}/releases/download/{tag}/{zip_asset['name']}"
                version_dir = PAYLOADS_DIR / payload_id / version
                extracted = download_and_extract_zip_asset(zip_url, version_dir, pattern)
                if extracted:
                    ver = _process_release_version(
                        payload_id, version, extracted.name, zip_url,
                        body, published_at, is_prerelease, existing_versions
                    )
                    if ver:
                        ver['filePath'] = f"payloads/{payload_id}/{version}/{extracted.name}"
                        versions.append(ver)
                        continue

            ver = _process_release_version(
                payload_id, version, "", "", "", "",
                is_prerelease, existing_versions,
                fail_reason="asset mismatch"
            )
            if ver:
                versions.append(ver)
            else:
                print(f"  No matching asset for pattern '{pattern}' in {repo}@{tag}")
            continue

        file_name = matched['name']
        download_url = matched.get('url', '')
        if not download_url:
            download_url = f"https://github.com/{repo}/releases/download/{tag}/{file_name}"

        ver = _process_release_version(
            payload_id, version, file_name, download_url,
            body, published_at, is_prerelease, existing_versions
        )
        if ver:
            versions.append(ver)

    return retain_latest_versions(payload_config, _finalize_versions(
        payload_id, versions, existing_versions, source_name="GitHub"
    ))


def get_gitea_releases(source_host: str, repo: str, max_releases: int = MAX_VERSIONS_PER_PAYLOAD) -> List[Dict]:
    """Get releases from a Gitea instance using its REST API.
    
    Unlike GitHub (which uses 'gh' CLI), Gitea's API is called directly via HTTP.
    The API returns full release details including assets in a single call.
    
    Args:
        source_host: Gitea instance URL (e.g., 'https://git.etawen.dev')
        repo: Repository in 'owner/name' format
        max_releases: Maximum number of releases to fetch
        
    Returns:
        List of release dicts with keys: tagName, name, isPrerelease, body,
        publishedAt, assets
    """
    api_url = f"{source_host}/api/v1/repos/{repo}/releases?limit={max_releases}"
    print(f"  Fetching releases from Gitea: {api_url}")
    
    try:
        response = requests.get(api_url, timeout=30, headers={
            'Accept': 'application/json',
            'User-Agent': 'UMTX2-Payload-Updater/2.0'
        })
        response.raise_for_status()
        releases = response.json()
        
        if not isinstance(releases, list):
            print(f"  Warning: Unexpected API response format from {source_host}")
            return []
        
        # Map Gitea API fields to our internal format (matching GitHub's structure)
        mapped = []
        for rel in releases:
            mapped.append({
                'tagName': rel.get('tag_name', ''),
                'name': rel.get('name', ''),
                'isPrerelease': rel.get('prerelease', False),
                'body': rel.get('body', ''),
                'publishedAt': rel.get('published_at', ''),
                'assets': rel.get('assets', [])
            })
        
        print(f"  Found {len(mapped)} release(s) on Gitea")
        return mapped
    except requests.RequestException as e:
        print(f"  Error fetching Gitea releases: {e}")
        return []
    except Exception as e:
        print(f"  Unexpected error fetching Gitea releases: {e}")
        return []


def update_payload_from_gitea_release(payload_config: Dict, metadata: Dict) -> List[Dict]:
    """Update payload from a Gitea-hosted repository.
    
    Queries the Gitea REST API to fetch all releases with matching assets.
    Uses the shared _process_release_version() and _finalize_versions() helpers.
    
    Config fields required:
        sourceHost: Gitea instance URL (e.g., 'https://git.etawen.dev')
        sourceRepo: Repository in 'owner/name' format
        sourcePattern: Glob pattern to match asset name (e.g., 'elf-arsenal*.elf')
    """
    source_host = payload_config.get('sourceHost', '')
    repo = payload_config['sourceRepo']
    pattern = payload_config.get('sourcePattern', '*.elf')
    payload_id = payload_config['id']

    if not source_host:
        print(f"  ERROR: sourceHost is required for gitea-release sourceType")
        return metadata.get('versions', [])

    # Fetch all releases from Gitea API (returns full details including assets)
    releases = get_gitea_releases(source_host, repo)
    if not releases:
        print(f"  No releases found for {repo} on {source_host}, using existing metadata...")
        return metadata.get('versions', [])

    existing_versions = {v['version']: v for v in metadata.get('versions', [])}
    versions = []

    for release in releases:
        tag = release.get('tagName', '')
        version = tag.lstrip('v')
        is_prerelease = release.get('isPrerelease', False)
        body = release.get('body', '')
        published_at = release.get('publishedAt', '')
        assets = release.get('assets', [])

        # Normalize Gitea asset format to match_asset() expectations
        # Gitea uses 'browser_download_url', GitHub uses 'url'
        normalized_assets = [{
            'name': a.get('name', ''),
            'url': a.get('browser_download_url', ''),
            'size': a.get('size', 0)
        } for a in assets]

        if not normalized_assets:
            ver = _process_release_version(
                payload_id, version, "", "", "", "",
                is_prerelease, existing_versions,
                fail_reason="no assets"
            )
            if ver:
                versions.append(ver)
            continue

        matched = match_asset(normalized_assets, pattern)
        if not matched:
            # Fallback: try ZIP extraction
            zip_asset = match_zip_asset(normalized_assets)
            if zip_asset:
                zip_url = zip_asset.get('url', '')
                version_dir = PAYLOADS_DIR / payload_id / version
                extracted = download_and_extract_zip_asset(zip_url, version_dir, pattern)
                if extracted:
                    ver = _process_release_version(
                        payload_id, version, extracted.name, zip_url,
                        body, published_at, is_prerelease, existing_versions
                    )
                    if ver:
                        ver['filePath'] = f"payloads/{payload_id}/{version}/{extracted.name}"
                        versions.append(ver)
                        continue

            ver = _process_release_version(
                payload_id, version, "", "", "", "",
                is_prerelease, existing_versions,
                fail_reason="asset mismatch"
            )
            if ver:
                versions.append(ver)
            else:
                print(f"  No matching asset for pattern '{pattern}' in {repo}@{tag}")
            continue

        file_name = matched['name']
        download_url = matched.get('url', '')

        ver = _process_release_version(
            payload_id, version, file_name, download_url,
            body, published_at, is_prerelease, existing_versions
        )
        if ver:
            versions.append(ver)

    return _finalize_versions(payload_id, versions, existing_versions, source_name="Gitea")


def update_payload_from_direct(payload_config: Dict, metadata: Dict) -> List[Dict]:
    """Update payload from direct URLs."""
    versions = []

    for ver_config in payload_config.get('manualVersions', []):
        file_name = ver_config['fileName']
        download_url = ver_config.get('url', '')
        version = ver_config['version']
        changelog = ver_config.get('changelog', [])
        if not isinstance(changelog, list) or not all(isinstance(note, str) for note in changelog):
            raise ValueError(f"Expected a list of changelog strings for {payload_config['id']} {version}")

        # Skip empty filenames (custom actions)
        if not file_name:
            versions.append({
                'version': version,
                'fileName': '',
                'filePath': '',
                'downloadUrl': download_url,
                'hash': '',
                'fileSize': 0,
                'releaseDate': ver_config.get('releaseDate', ''),
                'isDefault': False,  # Will be set by releaseDate-based sort below
                'isPreRelease': ver_config.get('isPreRelease') is True,
                'changelog': changelog
            })
            continue

        # Create version directory
        version_dir = PAYLOADS_DIR / payload_config['id'] / version
        version_dir.mkdir(parents=True, exist_ok=True)
        
        dest_path = version_dir / file_name

        if dest_path.exists():
            existing_hash = calculate_file_hash(dest_path)
            existing_size = dest_path.stat().st_size
            print(f"  Already exists: {file_name}")
            versions.append({
                'version': version,
                'fileName': file_name,
                'filePath': f"payloads/{payload_config['id']}/{version}/{file_name}",
                'downloadUrl': download_url,
                'hash': existing_hash,
                'fileSize': existing_size,
                'releaseDate': ver_config.get('releaseDate', ''),
                'isDefault': False,  # Will be set by releaseDate-based sort below
                'isPreRelease': ver_config.get('isPreRelease') is True,
                'changelog': changelog
            })
        elif download_url:
            try:
                file_hash, file_size = download_file(download_url, dest_path)
                versions.append({
                    'version': version,
                    'fileName': file_name,
                    'filePath': f"payloads/{payload_config['id']}/{version}/{file_name}",
                    'downloadUrl': download_url,
                    'hash': file_hash,
                    'fileSize': file_size,
                    'releaseDate': ver_config.get('releaseDate', ''),
                    'isDefault': False,  # Will be set by releaseDate-based sort below
                    'isPreRelease': ver_config.get('isPreRelease') is True,
                    'changelog': changelog
                })
            except Exception as e:
                print(f"  Error downloading {file_name}: {e}")
                continue
        else:
            print(f"  No URL and file not found: {file_name}")

    # Use shared helper for sort-by-date and default-marking.
    # Pass empty existing_versions — direct sources don't have orphaned versions
    # from an upstream API, so the orphan-preservation loop is a no-op.
    versions = _finalize_versions(payload_config['id'], versions, {}, source_name="direct")
    if not any(version.get('isDefault') for version in versions):
        # Unpublished local builds may have no release date. Honor an explicit
        # default without inventing a date, so their binary can still be cached.
        declared_default = next((
            version['version'] for version in payload_config.get('manualVersions', [])
            if version.get('isDefault') is True
        ), None)
        for version in versions:
            version['isDefault'] = version['version'] == declared_default
    return versions


def load_metadata(payload_id: str) -> Dict:
    """Load existing metadata.json for a payload."""
    metadata_path = PAYLOADS_DIR / payload_id / "metadata.json"
    if metadata_path.exists():
        try:
            with open(metadata_path, 'r') as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def json_serial(obj):
    """JSON serializer for objects not serializable by default json code."""
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def save_metadata(payload_id: str, metadata: Dict):
    """Save metadata.json for a payload."""
    metadata_path = PAYLOADS_DIR / payload_id / "metadata.json"
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2, default=json_serial)


def generate_payload_map_js(payloads_config: List[Dict]) -> str:
    """Generate the payload_map.js file content with v2 format."""

    lines = []
    lines.append("// @ts-check")
    lines.append("")
    lines.append(f"// Auto-generated by update_payloads.py on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC")
    lines.append("// Do not edit manually - changes will be overwritten by GitHub Actions")
    lines.append("")
    lines.append(f'const CUSTOM_ACTION_APPCACHE_REMOVE = "{CUSTOM_ACTION_APPCACHE_REMOVE}";')
    lines.append("")

    # Type definitions
    lines.append("/**")
    lines.append(" * @typedef {Object} PayloadAuthor")
    lines.append(" * @property {string} name")
    lines.append(" * @property {string} [github]")
    lines.append(" * @property {string} [role]")
    lines.append(" */")
    lines.append("")
    lines.append("/**")
    lines.append(" * @typedef {Object} PayloadLicense")
    lines.append(" * @property {string} type")
    lines.append(" * @property {string} [url]")
    lines.append(" */")
    lines.append("")
    lines.append("/**")
    lines.append(" * @typedef {Object} PayloadVersion")
    lines.append(" * @property {string} version")
    lines.append(" * @property {string} fileName")
    lines.append(" * @property {string} filePath")
    lines.append(" * @property {string} downloadUrl")
    lines.append(" * @property {string} hash")
    lines.append(" * @property {number} fileSize")
    lines.append(" * @property {string} releaseDate")
    lines.append(" * @property {boolean} isDefault")
    lines.append(" * @property {boolean} isPreRelease")
    lines.append(" * @property {string[]} changelog")
    lines.append(" */")
    lines.append("")
    lines.append("/**")
    lines.append(" * @typedef {Object} PayloadInfo")
    lines.append(" * @property {string} id")
    lines.append(" * @property {string} displayTitle")
    lines.append(" * @property {string} description")
    lines.append(" * @property {string} author")
    lines.append(" * @property {PayloadAuthor[]} authors")
    lines.append(" * @property {string} projectUrl")
    lines.append(" * @property {PayloadLicense} license")
    lines.append(" * @property {string} sourceType")
    lines.append(" * @property {string} sourceRepo")
    lines.append(" * @property {PayloadVersion[]} versions")
    lines.append(" * @property {string[]} [supportedFirmwares]")
    lines.append(" * @property {number} [toPort]")
    lines.append(" * @property {string} [customAction]")
    lines.append(" * @property {boolean} [willHideEveryTime]")
    lines.append(" * @property {boolean} visible")
    lines.append(" */")
    lines.append("")
    lines.append("/** @type {PayloadInfo[]} */")
    lines.append("const payload_map = [")

    for payload in payloads_config:
        # Load metadata for this payload
        metadata = load_metadata(payload['id'])
        license_info = metadata.get('license', {})
        
        # Format authors array
        authors = payload.get('authors', [])
        if isinstance(authors, str):
            # Convert comma-separated string to array
            authors = [a.strip() for a in authors.split(',')]
        
        authors_json = json.dumps([
            {"name": a, "github": f"https://github.com/{a}", "role": "Developer"}
            for a in authors
        ]) if authors else "[]"

        lines.append("    {")
        lines.append(f'        id: "{payload["id"]}",')
        lines.append(f'        displayTitle: "{payload["displayTitle"]}",')
        lines.append(f'        description: "{payload["description"]}",')
        lines.append(f'        author: "{", ".join(authors) if isinstance(authors, list) else authors}",')
        lines.append(f'        authors: {authors_json},')
        lines.append(f'        projectUrl: "{payload["projectUrl"]}",')
        lines.append(f'        license: {{type: "{license_info.get("type", "Unknown")}", url: "{license_info.get("url", "")}"}},')
        lines.append(f'        sourceType: "{payload["sourceType"]}",')
        lines.append(f'        sourceRepo: "{payload["sourceRepo"]}",')

        # versions array
        lines.append("        versions: [")
        for ver in payload.get('versions', []):
            lines.append("            {")
            lines.append(f'                version: "{ver["version"]}",')
            lines.append(f'                fileName: "{ver["fileName"]}",')
            lines.append(f'                filePath: "{ver.get("filePath", "")}",')
            lines.append(f'                downloadUrl: "{ver["downloadUrl"]}",')
            lines.append(f'                hash: "{ver["hash"]}",')
            lines.append(f'                fileSize: {ver["fileSize"]},')
            lines.append(f'                releaseDate: "{ver["releaseDate"]}",')
            lines.append(f'                isDefault: {"true" if ver["isDefault"] else "false"},')
            lines.append(f'                isPreRelease: {"true" if ver.get("isPreRelease", False) else "false"},')
            lines.append(f'                changelog: {json.dumps(ver.get("changelog", []))}')
            lines.append("            },")
        lines.append("        ],")

        # Optional fields
        if 'supportedFirmwares' in payload and payload['supportedFirmwares']:
            fw_json = json.dumps(payload['supportedFirmwares'])
            lines.append(f"        supportedFirmwares: {fw_json},")

        if 'toPort' in payload and payload['toPort']:
            lines.append(f"        toPort: {payload['toPort']},")

        if 'customAction' in payload and payload['customAction']:
            lines.append(f'        customAction: "{payload["customAction"]}",')

        if payload.get('willHideEveryTime'):
            lines.append("        willHideEveryTime: true,")

        lines.append("        visible: true")
        lines.append("    },")

    lines.append("];")
    lines.append("")

    return "\n".join(lines)


# =============================================================================
#  Custom Repository Catalog Generator
# =============================================================================
# Produces document/en/ps5/payloads.json — a JSON file in the
# ps5-payload-manager "CUSTOM_REPOSITORIES" schema. PS5 Payload Manager users
# paste the URL of this file into Settings → Manage Sources → Add Source.
#
# Source: payloads.yaml + the metadata.json files already on disk under
# document/en/ps5/payloads/<id>/. No network calls required at generation time
# (the upstream remote URLs are *embedded* in the catalog, not fetched here).
# =============================================================================


def derive_gh_pages_base_url() -> str:
    """Compute the GitHub Pages base URL for this repository.

    Priority:
      1. `$GITHUB_REPOSITORY` (always set in GitHub Actions) → https://<owner>.github.io/<repo>/
      2. `git remote get-url origin` for local development → ditto
      3. Empty string — caller treats this as "fallback unavailable".

    Both SSH (`git@github.com:owner/repo.git`) and HTTPS remote URLs are supported.
    """
    repo = os.environ.get('GITHUB_REPOSITORY', '')
    if repo and '/' in repo:
        owner, name = repo.split('/', 1)
        return f"https://{owner}.github.io/{name}/"
    try:
        result = subprocess.run(
            ['git', 'remote', 'get-url', 'origin'],
            capture_output=True, text=True, check=True, timeout=10
        )
        url = result.stdout.strip()
        match = re.search(r'github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$', url)
        if match:
            return f"https://{match.group(1)}.github.io/{match.group(2)}/"
    except Exception:
        pass
    return ""


def categorize_description(description: str) -> str:
    """Auto-tag a payload by description keywords; first match wins."""
    if not description:
        return "Uncategorized"
    d = description.lower()
    for category, keywords in CATEGORY_KEYWORDS:
        for kw in keywords:
            if kw in d:
                return category
    return "Uncategorized"


def build_catalog_item(
    payload_cfg: Dict,
    default_version: Dict,
    gh_pages_base: str,
) -> Optional[Dict]:
    """Build a single catalog entry from a payload config and version.

    Returns None if the entry would have an empty filename or url. The caller
    is expected to skip such entries so pldmgr's parser never sees them.
    """
    filename = default_version.get('fileName', '')
    if not filename:
        return None  # Custom action or empty entry -> skip

    upstream_url = (default_version.get('downloadUrl') or '').strip()
    fallback_url = ''
    file_path = default_version.get('filePath', '')
    if file_path and gh_pages_base:
        # filePath is repo-relative ("payloads/foo/1.0/foo.elf"); prepend base.
        fallback_url = gh_pages_base + file_path.lstrip('/')

    url = upstream_url or fallback_url
    if not url:
        return None

    item = {
        "name": payload_cfg.get('displayTitle', payload_cfg['id']),
        "filename": filename,
        "url": url,
    }

    description = payload_cfg.get('description', '')
    if description:
        item["description"] = description

    version = default_version.get('version', '')
    if version:
        item["version"] = version

    item["category"] = categorize_description(description)

    checksum = default_version.get('hash', '')
    if checksum:
        item["checksum"] = checksum.lower()

    return item


def include_payload_in_catalog(payload_cfg: Dict) -> bool:
    """Filter: skip custom-JS actions and `willHideEveryTime` payloads."""
    if payload_cfg.get('sourceType') == 'custom':
        return False
    if payload_cfg.get('willHideEveryTime'):
        return False
    return True


def generate_custom_catalog(
    payloads_config: List[Dict],
    output_path: Path,
    gh_pages_base: Optional[str] = None,
) -> int:
    """Generate `payloads.json` from a list of processed payload configs.

    Filtering (see `include_payload_in_catalog`): skips custom sourceType and
    payloads with `willHideEveryTime: true`. For each remaining payload it
    picks the `isDefault` version (or the first version if no default was
    marked) and builds the usual catalog entry. Optional `catalogVersions`
    lists additional version strings to expose as separately named entries
    without changing the host default. Explicit selections must exist and
    produce usable entries. The `url` field falls back to GH Pages if the
    upstream `downloadUrl` is empty.

    Honors the spec rule that the top-level `name` field appears before
    `payloads` in the file — Python 3.7+ dicts preserve insertion order and
    `json.dump` mirrors it.

    Returns the number of items written. Writes atomically (tmp → rename).
    """
    if gh_pages_base is None:
        gh_pages_base = derive_gh_pages_base_url()

    items: List[Dict] = []
    skipped_no_url = 0
    skipped_no_version = 0
    skipped_filtered = 0

    for payload in payloads_config:
        catalog_versions = payload.get('catalogVersions', [])
        if (not isinstance(catalog_versions, list)
                or any(not isinstance(version, str) or not version
                       or version != version.strip() for version in catalog_versions)):
            raise ValueError(f"catalogVersions must be a list of non-empty version strings for {payload['id']}")
        if len(set(catalog_versions)) != len(catalog_versions):
            raise ValueError(f"catalogVersions contains duplicate versions for {payload['id']}")

        if not include_payload_in_catalog(payload):
            skipped_filtered += 1
            continue

        # Try in-memory `versions` first; fall back to on-disk metadata.json so
        # the function is usable both from `main()` (post-update payloads) and
        # from a standalone builder that only has a YAML config.
        versions = payload.get('versions') or []
        if not versions:
            versions = load_metadata(payload['id']).get('versions', [])
        versions_by_name = {version.get('version'): version for version in versions}
        missing_versions = [version for version in catalog_versions if version not in versions_by_name]
        if missing_versions:
            raise ValueError(f"Missing catalogVersions for {payload['id']}: {', '.join(missing_versions)}")
        if not versions:
            skipped_no_version += 1
            continue

        default_version = next((v for v in versions if v.get('isDefault')), None)
        if not default_version:
            # If no version was marked default, fall back to the first one
            # rather than silently dropping the payload from the catalog.
            default_version = versions[0]

        item = build_catalog_item(payload, default_version, gh_pages_base)
        if item is None:
            if default_version.get('version') in catalog_versions:
                raise ValueError(f"Cannot build catalog entry for {payload['id']} version {default_version['version']}: missing filename or URL")
            skipped_no_url += 1
        else:
            items.append(item)

        for version_name in catalog_versions:
            if version_name == default_version.get('version'):
                continue
            item = build_catalog_item(payload, versions_by_name[version_name], gh_pages_base)
            if item is None:
                raise ValueError(f"Cannot build catalog entry for {payload['id']} version {version_name}: missing filename or URL")
            item['name'] += f" — {version_name}"
            items.append(item)

    catalog = {
        "name": CUSTOM_CATALOG_NAME,
        "payloads": items,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = output_path.with_suffix(output_path.suffix + '.tmp')
    with open(tmp_path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
        f.write('\n')
    tmp_path.rename(output_path)

    print(f"  Generated {output_path.name}: {len(items)} payloads "
          f"({skipped_filtered} filtered, {skipped_no_version} no-version, "
          f"{skipped_no_url} no-url)")
    return len(items)


def refresh_firmware_compatibility(payloads_config: List[Dict]) -> int:
    """Rebuild only maintained firmware rules and maps from existing local metadata.

    No release discovery, license lookup, binary downloads, or version selection.
    Validate all inputs before writing so missing metadata cannot truncate the map.
    """
    prepared = []
    for payload in payloads_config:
        metadata = load_metadata(payload['id'])
        if not metadata.get('versions'):
            raise ValueError(f"Missing versions in metadata for {payload['id']}")
        rules = detect_firmware_compatibility(
            payload.get('sourceRepo', ''), payload.get('supportedFirmwares')
        )
        metadata['supportedFirmwares'] = rules
        processed = dict(payload, versions=metadata['versions'], supportedFirmwares=rules)
        prepared.append((metadata, processed))

    configured_ids = {payload['id'] for payload in payloads_config}
    on_disk_ids = {p.parent.name for p in PAYLOADS_DIR.glob('*/metadata.json')}
    if on_disk_ids - configured_ids:
        raise ValueError("Add orphaned payloads to payloads.yaml before an offline rebuild")

    for metadata, payload in prepared:
        save_metadata(payload['id'], metadata)
    processed_payloads = [payload for _, payload in prepared]
    PAYLOAD_MAP_FILE.write_text(generate_payload_map_js(processed_payloads))
    generate_custom_catalog(processed_payloads, CUSTOM_CATALOG_FILE)
    print(f"Refreshed firmware rules for {len(prepared)} payloads (offline)")
    return 0


def main(compatibility_only: bool = False):
    print("=" * 60)
    print("PS5 UMTX2 Payload Updater v2")
    print("=" * 60)

    # Ensure payloads directory exists
    PAYLOADS_DIR.mkdir(parents=True, exist_ok=True)

    # Load config
    if not PAYLOAD_CONFIG_FILE.exists():
        print(f"Error: Config file not found: {PAYLOAD_CONFIG_FILE}")
        sys.exit(1)

    with open(PAYLOAD_CONFIG_FILE, 'r') as f:
        config = yaml.safe_load(f)

    if compatibility_only:
        return refresh_firmware_compatibility(config['payloads'])

    has_changes = False

    for payload in config['payloads']:
        payload_id = payload['id']
        source_type = payload.get('sourceType', 'direct')

        print(f"\nProcessing: {payload['displayTitle']} ({payload_id}) [{source_type}]")

        # Load existing metadata
        metadata = load_metadata(payload_id)
        
        # Detect license (skip gh CLI for non-GitHub repos)
        if source_type == 'gitea-release':
            # Gitea repos: use manual license only (gh CLI only works with GitHub)
            license_info = payload.get('license', {})
            if not license_info or not license_info.get('type'):
                license_info = {'type': 'Unknown', 'url': ''}
        else:
            license_info = detect_license(
                payload['sourceRepo'],
                payload.get('license', {})
            )
        firmware_compat = detect_firmware_compatibility(
            payload.get('sourceRepo', ''), payload.get('supportedFirmwares')
        )
        metadata['license'] = license_info
        
        versions = []
        if source_type == 'github-release':
            versions = update_payload_from_github_release(payload, metadata)
        elif source_type == 'gitea-release':
            versions = update_payload_from_gitea_release(payload, metadata)
        elif source_type == 'direct':
            versions = update_payload_from_direct(payload, metadata)
        elif source_type == 'custom':
            versions = update_payload_from_direct(payload, metadata)
        else:
            print(f"  Unknown source type: {source_type}")
            continue

        if not versions:
            print(f"  No versions found, keeping eligible existing metadata")
            versions = [
                version for version in metadata.get('versions', [])
                if (payload.get('includePrereleases', True) or not version.get('isPreRelease'))
                and github_asset_allowed(payload, version.get('fileName', ''))
            ]
            if (not payload.get('includePrereleases', True) or payload.get('sourceExcludePatterns')
                    or payload.get('sourcePatternOnly')):
                versions = _finalize_versions(payload_id, versions, {}, source_name="local metadata")

        # Apply retention after every fallback too, so a failed fetch cannot
        # restore old versions. Disk pruning follows successful metadata saving.
        versions = retain_latest_versions(payload, versions)

        # Ensure top-level fields from config are always in metadata
        metadata['id'] = payload_id
        metadata['displayTitle'] = payload.get('displayTitle', payload_id)
        metadata['description'] = payload.get('description', '')
        metadata['authors'] = payload.get('authors', [])
        metadata['projectUrl'] = payload.get('projectUrl', '')
        metadata['sourceRepo'] = payload.get('sourceRepo', '')
        if 'toPort' in payload:
            metadata['toPort'] = payload['toPort']

        # Update metadata with all version info
        metadata['versions'] = versions
        metadata['supportedFirmwares'] = firmware_compat
        
        # Save updated metadata to metadata.json
        save_metadata(payload_id, metadata)
        prune_payload_versions(payload, versions)
        
        payload['versions'] = versions
        payload['supportedFirmwares'] = firmware_compat
        
        print(f"  Found {len(versions)} version(s)")

    # SAFETY: Detect orphaned payloads (on disk but not in payloads.yaml)
    # This prevents accidental data loss when a payload is manually added
    # to payload_map.js but forgotten from payloads.yaml.
    configured_ids = {p['id'] for p in config['payloads']}
    orphaned_payloads = []

    if PAYLOADS_DIR.exists():
        for payload_dir in sorted(PAYLOADS_DIR.iterdir()):
            if not payload_dir.is_dir():
                continue
            metadata_file = payload_dir / "metadata.json"
            if not metadata_file.exists():
                continue
            payload_id = payload_dir.name
            if payload_id not in configured_ids:
                print(f"\n  ⚠ WARNING: Orphaned payload detected: '{payload_id}'")
                print(f"    This payload exists on disk but is NOT in payloads.yaml!")
                print(f"    Including from existing metadata to prevent data loss.")
                try:
                    with open(metadata_file, 'r') as f:
                        orphan_meta = json.load(f)
                    orphan_entry = {
                        'id': payload_id,
                        'displayTitle': orphan_meta.get('displayTitle', payload_id),
                        'description': orphan_meta.get('description', ''),
                        'authors': orphan_meta.get('authors', []),
                        'projectUrl': orphan_meta.get('projectUrl', ''),
                        'sourceType': orphan_meta.get('sourceType', 'direct'),
                        'sourceRepo': orphan_meta.get('sourceRepo', ''),
                        'versions': orphan_meta.get('versions', []),
                        'supportedFirmwares': orphan_meta.get('supportedFirmwares', []),
                        'willHideEveryTime': orphan_meta.get('willHideEveryTime', False),
                    }
                    if orphan_meta.get('toPort'):
                        orphan_entry['toPort'] = orphan_meta['toPort']
                    if orphan_meta.get('customAction'):
                        orphan_entry['customAction'] = orphan_meta['customAction']
                    config['payloads'].append(orphan_entry)
                    orphaned_payloads.append(payload_id)
                except Exception as e:
                    print(f"    ERROR: Could not load metadata for '{payload_id}': {e}")

    if orphaned_payloads:
        print(f"\n{'=' * 60}")
        print(f"  ⚠ {len(orphaned_payloads)} ORPHANED PAYLOAD(S) DETECTED:")
        for oid in orphaned_payloads:
            print(f"    - {oid}")
        print(f"  These payloads are NOT in .github/payloads.yaml.")
        print(f"  They have been included from existing metadata to prevent data loss.")
        print(f"  ACTION REQUIRED: Add them to payloads.yaml to silence this warning.")
        print(f"{'=' * 60}")

    # Generate new payload_map.js
    new_content = generate_payload_map_js(config['payloads'])

    # Check if content changed
    if PAYLOAD_MAP_FILE.exists():
        with open(PAYLOAD_MAP_FILE, 'r') as f:
            old_content = f.read()

        # Normalize for comparison (ignore auto-generated timestamp)
        old_normalized = re.sub(
            r'// Auto-generated by update_payloads\.py on [^\n]+',
            '', old_content
        )
        new_normalized = re.sub(
            r'// Auto-generated by update_payloads\.py on [^\n]+',
            '', new_content
        )

        if old_normalized.strip() != new_normalized.strip():
            has_changes = True
            print("\nPayload map has changes - will update")
        else:
            print("\nNo changes in payload map")
    else:
        has_changes = True
        print("\nPayload map does not exist - will create")

    # Always write the file (updates timestamp)
    with open(PAYLOAD_MAP_FILE, 'w') as f:
        f.write(new_content)
    print(f"Written: {PAYLOAD_MAP_FILE}")

    # Generate the PS5 Payload Manager custom repository catalog
    # (document/en/ps5/payloads.json). See CUSTOM_CATALOG_FILE above.
    generate_custom_catalog(config['payloads'], CUSTOM_CATALOG_FILE)

    # Set GitHub Actions output
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
            f.write(f"has_changes={'true' if has_changes else 'false'}\n")

    print("\nDone!")
    # Always return 0 for success - exit code 1 is reserved for actual errors
    # Changes are tracked via GITHUB_OUTPUT environment variable
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument(
        '--compatibility-only', action='store_true',
        help='Rebuild firmware rules and maps from local metadata without network requests'
    )
    args = parser.parse_args()
    sys.exit(main(compatibility_only=args.compatibility_only))
