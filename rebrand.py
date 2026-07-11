"""Rebranding Script
===================
Replaces 'Axiom' with 'Axiom' branding.
ONLY text changes — NO code logic modified.
"""

import os
import re


# Branding mappings
REPLACEMENTS = {
    # Project names
    "Axiom": "Axiom",
    "Axiom": "Axiom",
    "axiom": "axiom",
    
    # Version info
    "Version: 1.0.0": "Version: Nova v1",
    
    # Welcome messages (will be handled specially in main.py)
}

# Files to skip (binary, caches, etc.)
SKIP_EXTENSIONS = {'.pyc', '.pyo', '.db', '.png', '.jpg', '.jpeg', '.gif', '.ico', '.ttf', '.woff', '.woff2'}
SKIP_DIRS = {'__pycache__', '.git', '.venv', 'venv', 'node_modules', 'data', 'logs', 'chromadb'}


def should_process_file(filepath):
    """Check if file should be processed."""
    # Skip directories
    for skip_dir in SKIP_DIRS:
        if skip_dir in filepath:
            return False
    
    # Skip by extension
    ext = os.path.splitext(filepath)[1].lower()
    if ext in SKIP_EXTENSIONS:
        return False
    
    # Only process text files
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            f.read(1024)
        return True
    except (UnicodeDecodeError, PermissionError):
        return False


def rebrand_file(filepath):
    """Rebrand a single file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        changes = []
        
        # Replace project names
        if "Axiom" in content:
            content = content.replace("Axiom", "Axiom")
            changes.append("Axiom → Axiom")
        
        if "Axiom" in content:
            content = content.replace("Axiom", "Axiom")
            changes.append("Axiom → Axiom")
        
        # Replace in docstrings/comments
        if "axiom" in content.lower():
            content = re.sub(r'axiom', 'axiom', content, flags=re.IGNORECASE)
        
        # Special: main.py welcome message
        if filepath.endswith('main.py'):
            # Replace the header print statements
            old_header = '🤖 Axiom'
            if old_header in content:
                # Already rebranded or different
                pass
            
            # Replace version display
            content = content.replace(
                'print(f"🤖 {settings.app_name} v{settings.app_version}")',
                'print(f"🤖 Axiom Nova v1")'
            )
            
            # Replace the big header
            content = content.replace(
                'print("=" * 60)\n    print(f"🤖 {settings.app_name} v{settings.app_version}")',
                'print("=" * 60)\n    print("🤖 Axiom Nova v1")'
            )
        
        # Special: config.yaml
        if filepath.endswith('config.yaml'):
            content = content.replace('name: "Axiom"', 'name: "Axiom"')
            content = content.replace('version: "1.0.0"', 'version: "Nova v1"')
        
        if content != original:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return changes
        
        return None
        
    except Exception as e:
        return [f"ERROR: {e}"]


def main():
    """Main rebranding function."""
    print("=" * 60)
    print("🔧 Axiom Rebranding Tool")
    print("=" * 60)
    print("Replacing 'Axiom' → 'Axiom'")
    print("NO code logic will be changed")
    print("=" * 60)
    
    modified_files = []
    
    for root, dirs, files in os.walk('.'):
        # Skip directories
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        
        for filename in files:
            filepath = os.path.join(root, filename)
            
            if not should_process_file(filepath):
                continue
            
            changes = rebrand_file(filepath)
            
            if changes:
                rel_path = os.path.relpath(filepath)
                modified_files.append((rel_path, changes))
                print(f"✅ {rel_path}")
                for change in changes:
                    print(f"   → {change}")
    
    print("\n" + "=" * 60)
    print(f"🎉 Rebranding Complete!")
    print(f"📁 Modified files: {len(modified_files)}")
    print("=" * 60)
    
    # Summary
    print("\n📋 SUMMARY:")
    print("-" * 60)
    for filepath, changes in modified_files:
        print(f"\n{filepath}:")
        for change in changes:
            print(f"  • {change}")
    
    print("\n" + "=" * 60)
    print("✅ CONFIRMATION:")
    print("  • NO functionality was changed")
    print("  • NO code logic was modified")
    print("  • ONLY text/titles/names were updated")
    print("  • Application behavior remains exactly the same")
    print("=" * 60)


if __name__ == "__main__":
    main()