import os
import glob
from typing import List, Dict

class WorkspaceManager:
    def __init__(self, root_dir: str):
        self.root_dir = os.path.abspath(root_dir)
        if not os.path.exists(self.root_dir):
            raise FileNotFoundError(f"Directory not found: {self.root_dir}")

    def get_context_map(self) -> Dict[str, str]:
        """Builds a map of file paths to file contents, excluding hidden dirs."""
        context = {}
        for root, dirs, files in os.walk(self.root_dir):
            # Exclude hidden directories like .git
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            for file in files:
                if file.startswith('.'):
                    continue
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, self.root_dir)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        context[rel_path] = f.read()
                except (UnicodeDecodeError, IOError):
                    # Skip binary files or unreadable files
                    pass
        return context

    def write_file(self, rel_path: str, content: str) -> None:
        """Safely writes content to a file in the workspace."""
        if rel_path.startswith('..') or rel_path.startswith('/') or rel_path.startswith('\\'):
            raise ValueError("Invalid path: Must be relative to workspace root.")
        
        # Check if any path segment starts with '.'
        parts = os.path.normpath(rel_path).split(os.sep)
        if any(p.startswith('.') for p in parts):
            raise ValueError("Invalid path: Cannot modify hidden files or directories.")

        file_path = os.path.join(self.root_dir, rel_path)
        
        # Ensure we don't write outside root_dir
        if not os.path.abspath(file_path).startswith(self.root_dir):
             raise ValueError("Invalid path: Directory traversal not allowed.")

        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def read_file(self, rel_path: str) -> str:
        """Reads a specific file from the workspace."""
        file_path = os.path.join(self.root_dir, rel_path)
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
