#!/usr/bin/env python3
"""Run the docker compose test matrix and aggregate exit codes cross-platform."""

import os
import subprocess
import sys

compose_file = sys.argv[1] if len(sys.argv) > 1 else 'compose-tests.yml'

env = os.environ.copy()
env.setdefault('COMPOSE_PROGRESS', 'plain')


def run(*args, **kw):
    return subprocess.run(args, env=env, **kw)


# Start everything detached; compose returns immediately.
subprocess.run(
    ['docker', 'compose', '-f', compose_file, 'up', '-d', '--quiet-pull'],
    env=env,
    check=True,
)

# Container IDs, in compose order.
ids = subprocess.check_output(
    ['docker', 'compose', '-f', compose_file, 'ps', '-q'],
    env=env,
    text=True,
).split()

# Wait on each; collect non-zero exits.
failed = []
for cid in ids:
    name = (
        subprocess.check_output(
            ['docker', 'inspect', '-f', '{{.Name}}', cid],
            env=env,
            text=True,
        )
        .strip()
        .lstrip('/')
    )
    code = subprocess.check_output(
        ['docker', 'wait', cid],
        env=env,
        text=True,
    ).strip()
    status = 'PASS' if code == '0' else f'FAIL (exit {code})'
    print(f'{name}: {status}')
    if code != '0':
        failed.append(name)


if failed:
    print(f'\nFailed services: {", ".join(failed)}', file=sys.stderr)
    sys.exit(1)

# Clean up stopped containers so the next run starts fresh.
subprocess.run(
    ['docker', 'compose', '-f', compose_file, 'down'],
    env=env,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)

print('\nALL VERSIONS PASSED')
