"""Manage personal coding instructions without copying profile contents."""
import argparse
import os
from pathlib import Path
import tempfile

START = b'<!-- code-like-me:start -->'
END = b'<!-- code-like-me:end -->'
BLOCK = b'\n\n' + START + b"""
Before writing or changing code, read ~/.code-like-me/profile.md if present.
Apply its shared preferences and read only matching language and framework
files listed there. Respect the current task, project requirements, security
and correctness first. Check the diff against applicable preferences.
Skip missing files silently. Never update preferences from edits automatically.
""" + END + b'\n'


def targets():
    home = Path.home()
    codex = Path(os.getenv('CODEX_HOME') or home / '.codex').expanduser().resolve()
    claude = Path(os.getenv('CLAUDE_CONFIG_DIR') or home / '.claude').expanduser().resolve()
    override = codex / 'AGENTS.override.md'
    normal = codex / 'AGENTS.md'
    return {
        'codex': [override, normal] if override.is_file() and override.read_bytes().strip()
                 else [normal, override],
        'claude': [claude / 'CLAUDE.md'],
        'gemini': [home / '.gemini/GEMINI.md'],
    }


def save(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        try:
            f.write(data)
            f.close()
            if path.exists():
                temp.chmod(path.stat().st_mode & 0o777)
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def manage(action, agents):
    paths = targets()
    if action == 'enable':
        profile = Path.home() / '.code-like-me/profile.md'
        if not profile.is_file() or not profile.read_bytes().strip():
            raise ValueError(f'Create a reviewed profile first at {profile}')
    changes = {}
    for agent in dict.fromkeys(agents):
        for index, path in enumerate(paths[agent]):
            if path.is_symlink() and action != 'status':
                raise ValueError(f'Refusing to replace symlink: {path}')
            old = path.read_bytes() if path.exists() else b''
            present = BLOCK in old
            if old.count(START) != int(present) or old.count(END) != int(present):
                raise ValueError(f'Review modified or incomplete block in {path}')
            if action == 'status':
                if not index or present:
                    state = 'shadowed' if index else 'enabled' if present else 'disabled'
                    print(agent, state, path)
                continue
            if action == 'enable' and not index:
                if not present:
                    changes[path] = old + BLOCK
            elif present:
                changes[path] = old.replace(BLOCK, b'', 1)
    for path, data in changes.items():
        save(path, data)
        print('Updated', path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['enable', 'disable', 'status', 'uninstall'])
    parser.add_argument('agents', nargs='+', choices=['codex', 'claude', 'gemini'])
    args = parser.parse_args()
    try:
        manage(args.action, args.agents)
    except (OSError, ValueError) as error:
        parser.error(str(error))
