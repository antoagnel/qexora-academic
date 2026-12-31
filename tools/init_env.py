"""Create a local .env without printing secrets or replacing an existing file."""
import os
from pathlib import Path
import secrets


def initialize(root):
    template = (root / '.env.example').read_text(encoding='utf-8')
    data = template.replace('SECRET_KEY=\n', 'SECRET_KEY=' + secrets.token_hex(32) + '\n', 1)
    if data == template:
        raise ValueError('Missing SECRET_KEY slot in .env.example')
    fd = os.open(root / '.env', os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        stream.write(data)


if __name__ == '__main__':
    try:
        initialize(Path(__file__).resolve().parents[1])
    except FileExistsError:
        raise SystemExit('Keeping your existing .env. See docs/setup.md for configuration.')
    print('Local .env created. Confirm the MongoDB address before seeding.')
