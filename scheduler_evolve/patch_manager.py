"""
Patch manager for applying patches to dependencies (openevolve and vllm).
"""

import os
import subprocess
import logging
from pathlib import Path
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PatchManager:
    """Manages applying and reverting patches to dependency repositories."""

    def __init__(self, root_dir: Optional[str] = None):
        self.root_dir = Path(root_dir) if root_dir else Path(__file__).parent.parent
        self.deps_dir = self.root_dir / "deps"
        self.patches_dir = self.root_dir / "patches"

    def apply_patch(self, dep_name: str, patch_file: str) -> bool:
        """
        Apply a patch file to a dependency.

        Args:
            dep_name: Name of dependency ('openevolve' or 'vllm')
            patch_file: Path to patch file (relative to patches/ or absolute)

        Returns:
            True if successful, False otherwise
        """
        dep_path = self.deps_dir / dep_name
        if not dep_path.exists():
            logger.error(f"Dependency not found: {dep_path}")
            return False

        patch_path = Path(patch_file)
        if not patch_path.is_absolute():
            patch_path = self.patches_dir / patch_file

        if not patch_path.exists():
            logger.error(f"Patch file not found: {patch_path}")
            return False

        try:
            result = subprocess.run(
                ["git", "apply", str(patch_path)],
                cwd=dep_path,
                capture_output=True,
                text=True,
                check=True
            )
            logger.info(f"Successfully applied patch {patch_file} to {dep_name}")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to apply patch: {e.stderr}")
            return False

    def revert_patch(self, dep_name: str, patch_file: str) -> bool:
        """
        Revert a previously applied patch.

        Args:
            dep_name: Name of dependency ('openevolve' or 'vllm')
            patch_file: Path to patch file

        Returns:
            True if successful, False otherwise
        """
        dep_path = self.deps_dir / dep_name
        if not dep_path.exists():
            logger.error(f"Dependency not found: {dep_path}")
            return False

        patch_path = Path(patch_file)
        if not patch_path.is_absolute():
            patch_path = self.patches_dir / patch_file

        try:
            result = subprocess.run(
                ["git", "apply", "-R", str(patch_path)],
                cwd=dep_path,
                capture_output=True,
                text=True,
                check=True
            )
            logger.info(f"Successfully reverted patch {patch_file} from {dep_name}")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to revert patch: {e.stderr}")
            return False

    def reset_dep(self, dep_name: str, hard: bool = False) -> bool:
        """
        Reset a dependency repository to clean state.

        Args:
            dep_name: Name of dependency ('openevolve' or 'vllm')
            hard: If True, perform hard reset (discard all changes)

        Returns:
            True if successful, False otherwise
        """
        dep_path = self.deps_dir / dep_name
        if not dep_path.exists():
            logger.error(f"Dependency not found: {dep_path}")
            return False

        try:
            if hard:
                subprocess.run(
                    ["git", "reset", "--hard", "HEAD"],
                    cwd=dep_path,
                    capture_output=True,
                    text=True,
                    check=True
                )
                logger.info(f"Hard reset {dep_name} to HEAD")
            else:
                subprocess.run(
                    ["git", "checkout", "--", "."],
                    cwd=dep_path,
                    capture_output=True,
                    text=True,
                    check=True
                )
                logger.info(f"Cleaned up changes in {dep_name}")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to reset: {e.stderr}")
            return False

    def create_patch(self, dep_name: str, output_file: str) -> bool:
        """
        Create a patch file from current changes in a dependency.

        Args:
            dep_name: Name of dependency ('openevolve' or 'vllm')
            output_file: Path to output patch file

        Returns:
            True if successful, False otherwise
        """
        dep_path = self.deps_dir / dep_name
        if not dep_path.exists():
            logger.error(f"Dependency not found: {dep_path}")
            return False

        output_path = Path(output_file)
        if not output_path.is_absolute():
            output_path = self.patches_dir / output_file

        # Ensure patches directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            with open(output_path, 'w') as f:
                subprocess.run(
                    ["git", "diff"],
                    cwd=dep_path,
                    stdout=f,
                    check=True
                )
            logger.info(f"Created patch file: {output_path}")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to create patch")
            return False
