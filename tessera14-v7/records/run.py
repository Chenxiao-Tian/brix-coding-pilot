#!/usr/bin/env python3
"""Local, cooperative Linux trial recorder. Invoked as ./run from a prepared directory."""
import argparse
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
META = HERE / '.trial'
LIMIT = 2 * 1024**3


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='milliseconds')


def save(path, value):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')
    tmp.replace(path)


def init():
    parser = argparse.ArgumentParser(description='Prepare a trial without starting its clock.')
    parser.add_argument('directory', type=Path)
    parser.add_argument('--cpus', required=True, help='Two available logical CPU IDs, e.g. 0,1')
    parser.add_argument('--seconds', type=int, default=3600)
    args = parser.parse_args(sys.argv[2:])
    cpus = [int(c) for c in args.cpus.split(',')]
    if len(cpus) != 2 or cpus[0] == cpus[1] or not set(cpus) <= os.sched_getaffinity(0):
        parser.error('Choose two distinct CPUs in the current affinity set')
    if not 0 < args.seconds <= 3600:
        parser.error('Duration must be between 1 and 3600 seconds')
    root = args.directory.resolve()
    root.mkdir(parents=True, exist_ok=True)
    if (root / 'run').exists() or (root / '.trial').exists():
        parser.error('Refusing to overwrite an existing run or trial')
    meta = root / '.trial'
    meta.mkdir(mode=0o700)
    (meta / 'calls').mkdir()
    (meta / 'answers').mkdir()
    shutil.copyfile(__file__, root / 'run')
    (root / 'run').chmod(0o500)
    save(meta / 'config.json', dict(cpus=cpus, seconds=args.seconds, as_bytes=LIMIT,
                                    runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    print('Ready. Timer starts on first ./run invocation.')


def reserve():
    with (META / 'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        clock = META / 'clock.json'
        if not clock.exists():
            save(clock, dict(start=time.monotonic(), utc=utc()))
        start = json.loads(clock.read_text())['start']
        calls = META / 'calls'
        dst = calls / ('%06d' % (len(list(calls.iterdir())) + 1))
        dst.mkdir()
        return start, dst


def snapshot():
    """Keep complete, immutable copies even after a later command rewrites answer.txt."""
    path = HERE / 'answer.txt'
    folder = META / 'answers'
    try:
        if not stat.S_ISREG(path.lstat().st_mode):
            return {'error': 'not regular'}
        digest = hashlib.sha256()
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp, path.open('rb') as inp:
            before = os.fstat(inp.fileno())
            while chunk := inp.read(1 << 20):
                digest.update(chunk)
                tmp.write(chunk)
            after = os.fstat(inp.fileno())
        sha = digest.hexdigest()
        saved = folder / (sha + '.txt')
        if saved.exists():
            os.unlink(tmp.name)
        else:
            os.replace(tmp.name, saved)
        return dict(sha256=sha, size=after.st_size, mtime_ns=after.st_mtime_ns,
                    stable=(before.st_mtime_ns, before.st_size) == (after.st_mtime_ns, after.st_size))
    except FileNotFoundError:
        return None
    except OSError as exc:
        return {'error': str(exc)}


def echo(path, stream):
    try:
        with path.open('rb') as source:
            shutil.copyfileobj(source, stream.buffer)
            stream.flush()
    except BrokenPipeError:
        pass  # Full output survives in the log directory.


def run():
    os.chdir(HERE)
    cfg = json.loads((META / 'config.json').read_text())
    start, dst = reserve()
    end = start + cfg['seconds']
    now = time.monotonic()
    info = dict(utc=utc(), elapsed=now-start, remaining=end-now)
    save(dst / 'entry.json', info)
    code = 0
    status = 'time'
    child = None
    out, err = dst / 'stdout', dst / 'stderr'
    out.touch()
    err.touch()
    def interrupt(*_):
        raise KeyboardInterrupt
    for signo in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(signo, interrupt)
    try:
        if now >= end:
            status, code = 'expired', 124
        elif sys.argv[1:] != ['--time']:
            if len(sys.argv) == 1 and not sys.stdin.isatty():
                cmd = sys.stdin.read()
            elif len(sys.argv) == 2:
                cmd = sys.argv[1]
            elif len(sys.argv) == 3 and sys.argv[1] == '--command':
                cmd = sys.argv[2]
            else:
                raise ValueError('Use ./run "shell code", ./run <<... or ./run --time')
            (dst / 'command.sh').write_text(cmd)
            info['before'] = snapshot()
            save(dst / 'entry.json', info)

            def limits():
                os.sched_setaffinity(0, cfg['cpus'])
                resource.setrlimit(resource.RLIMIT_AS, (cfg['as_bytes'], cfg['as_bytes']))

            env = dict(os.environ, OPENBLAS_NUM_THREADS='2', MKL_NUM_THREADS='2',
                       OMP_NUM_THREADS='2', NUMEXPR_NUM_THREADS='2')
            with out.open('wb') as so, err.open('wb') as se:
                if time.monotonic() >= end:
                    raise subprocess.TimeoutExpired('bash', 0)
                child = subprocess.Popen(['/bin/bash', str(dst / 'command.sh')], env=env,
                                         stdout=so, stderr=se, start_new_session=True, preexec_fn=limits)
                code = child.wait(timeout=max(0, end - time.monotonic()))
                status = 'completed'
    except subprocess.TimeoutExpired:
        status, code = 'deadline', 124
    except KeyboardInterrupt:
        status, code = 'interrupted', 130
    except Exception as exc:
        status, code = 'runner_error', 125
        info['error'] = repr(exc)
        print(exc, file=sys.stderr)
    finally:
        if child is not None:
            try:
                os.killpg(child.pid, signal.SIGKILL)  # Only this invocation's own process group.
            except ProcessLookupError:
                pass
            child.wait()
        finish = time.monotonic()
        info.update(status=status, exit=code, finish_utc=utc(), finish_elapsed=finish-start,
                    remaining_after=end-finish, after=snapshot() if now < end else None)
        info.update(stdout_bytes=out.stat().st_size, stderr_bytes=err.stat().st_size)
        save(dst / 'result.json', info)
        echo(out, sys.stdout)
        echo(err, sys.stderr)
        print(f"[trial {dst.name} {status} rc={code} elapsed={finish-start:.2f}s "
              f"remaining={max(0,end-finish):.2f}s]", file=sys.stderr)
    return code if code >= 0 else 128-code


if __name__ == '__main__':
    if sys.argv[1:2] == ['init'] and Path(__file__).name != 'run':
        init()
    else:
        sys.exit(run())
