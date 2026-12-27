"""One optional watchdog per foreground program. Never signal a PID from disk."""

import fcntl
import json
import signal
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

from core.runtime import BASE, atomic, inside, launch, require
from desktop import terminate

FILES = {
    "go": (
        "server.go",
        """package main
import ("net/http"; "log")
func main(){log.Fatal(http.ListenAndServe("127.0.0.1:8090",http.FileServer(http.Dir("/srv/milk/public"))))}
""",
    ),
    "nginx": (
        "nginx.conf",
        "pid /srv/milk/ngx.pid; error_log stderr; events {} http { access_log off; server { listen 127.0.0.1:8082; root /srv/milk/public; } }",
    ),
    "apache": (
        "httpd.conf",
        """ServerRoot "/etc/httpd"
Listen 127.0.0.1:8083
ServerName localhost
PidFile /srv/milk/httpd.pid
ErrorLog /dev/stderr
LoadModule mpm_event_module /usr/lib/httpd/modules/mod_mpm_event.so
LoadModule authz_core_module /usr/lib/httpd/modules/mod_authz_core.so
LoadModule unixd_module /usr/lib/httpd/modules/mod_unixd.so
DocumentRoot /srv/milk/public
<Directory "/srv/milk/public">
    Require all granted
</Directory>
""",
    ),
}


def definitions():
    data = json.loads((BASE / "configs/services.json").read_text())
    for name, row in data.items():
        require(
            name.isalnum()
            and isinstance(row["args"], list)
            and row["args"]
            and all(isinstance(x, str) and x for x in row["args"])
            and 1024 <= row["port"] <= 65535,
            "Bad service",
        )
        require(all(d in data for d in row.get("needs", [])), "Unknown dependency")
    return data


def order(data, key, seen=()):
    require(key in data and key not in seen, "Unknown service or cyclic dependency")
    result = []
    for dep in data[key].get("needs", []):
        result.extend(order(data, dep, (*seen, key)))
    return list(dict.fromkeys([*result, key]))


def listening(port):
    with socket.socket() as s:
        s.settimeout(0.25)
        return s.connect_ex(("127.0.0.1", port)) == 0


def active(state):
    if not (state / "lease").is_file():
        return False
    try:
        with (state / "lease").open() as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return True
    return False


def provision(root, name):
    folder = inside(root, "srv/milk")
    for sub in ("public", "logs", name):
        inside(root, "srv/milk/" + sub).mkdir(parents=True, exist_ok=True, mode=0o700)
    if name in FILES:
        path, text = FILES[name]
        f = folder / path
        if not f.exists():
            atomic(f, text)
        require(
            not f.is_symlink() and f.read_text() == text, "Review modified service configuration"
        )
    if name == "postgres":
        require(
            (folder / "postgres/PG_VERSION").is_file(),
            "Initialize with initdb -D /srv/milk/postgres first",
        )
    if name == "mariadb":
        require((folder / "mysql/mysql").is_dir(), "Initialize MariaDB under /srv/milk/mysql first")


def rotate(path):
    require(not path.is_symlink(), "Refusing service log link")
    if path.exists() and path.stat().st_size >= 512 * 1024:
        path.replace(path.with_suffix(".old"))


def relay(pipe, path):
    with pipe:
        while chunk := pipe.read1(8192):
            rotate(path)
            with path.open("ab") as f:
                f.write(chunk)


def watch(target, cfg, key, state, row):
    with (state / "lease").open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        stop = state / "stop"
        stop.unlink(missing_ok=True)

        def request(sig, frame):
            atomic(stop, "stop")

        signal.signal(signal.SIGTERM, request)
        signal.signal(signal.SIGHUP, request)
        for attempt in range(3):
            require(not listening(row["port"]), "Port already occupied")
            child = launch(
                target.root,
                cfg,
                row["args"],
                spawn=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
            writer = threading.Thread(
                target=relay, args=(child.stdout, state / "service.log"), daemon=True
            )
            writer.start()
            try:
                while child.poll() is None and not stop.exists():
                    time.sleep(0.25)
            finally:
                terminate(child)
                writer.join(3)
            if stop.exists():
                return
            time.sleep(2**attempt)
            if stop.exists():
                return
        raise ValueError("Restart limit reached")


def service(target, cfg, action, key=None):
    data = definitions()
    base = target.state / "services"
    require(not base.is_symlink(), "Refusing service link")
    if action in ("list", "boot") or (action == "status" and not key):
        for n, row in data.items():
            state = base / n
            enabled = (state / "enabled").exists()
            if action == "boot":
                if enabled:
                    service(target, cfg, "start", n)
            else:
                print(
                    n,
                    row["package"],
                    row["port"],
                    "running" if active(state) else "stopped",
                    "auto" if enabled else "manual",
                )
        return
    require(key in data, "Select a service")
    state = base / key
    require(not state.is_symlink(), "Refusing service link")
    state.mkdir(mode=0o700, exist_ok=True, parents=True)
    row = data[key]
    require(not (state / "lease").is_symlink(), "Unexpected service lease link")
    if action == "watch":
        return watch(target, cfg, key, state, row)
    if action == "enable":
        return atomic(state / "enabled", "yes")
    if action == "disable":
        return (state / "enabled").unlink(missing_ok=True)
    if action == "logs":
        for path in ("supervisor.log", "service.log"):
            if (state / path).is_file():
                print((state / path).read_text(errors="replace")[-16000:])
        return
    if action in ("status", "health"):
        running = active(state)
        ok = running and listening(row["port"])
        print(key, "healthy" if ok else "starting or unhealthy" if running else "stopped")
        return 0 if ok or action == "status" else 1
    if action in ("stop", "restart"):
        if active(state):
            atomic(state / "stop", "stop")
            for _ in range(65):
                if not active(state):
                    break
                time.sleep(0.2)
            require(not active(state), "Shutdown pending")
        if action == "stop":
            return
    require(action in ("start", "restart"), "Unknown service action")
    for n in order(data, key):
        s = base / n
        require(not s.is_symlink(), "Refusing dependency link")
        if active(s):
            continue
        spec = data[n]
        require(
            inside(target.root, "usr/bin/" + spec["args"][0]).exists(),
            "Install " + spec["package"] + " first",
        )
        require(not listening(spec["port"]), "Port occupied")
        provision(target.root, n)
        s.mkdir(mode=0o700, exist_ok=True, parents=True)
        log = s / "supervisor.log"
        rotate(log)
        with log.open("ab") as f:
            proc = subprocess.Popen(
                [
                    sys.executable,
                    str(Path(sys.argv[0]).resolve()),
                    "service",
                    "--name",
                    target.name,
                    "watch",
                    n,
                ],
                stdin=subprocess.DEVNULL,
                stdout=f,
                stderr=f,
                start_new_session=True,
            )
        for _ in range(150):
            if proc.poll() is not None:
                break
            if active(s) and listening(spec["port"]):
                break
            time.sleep(0.2)
        if proc.poll() is not None or not listening(spec["port"]):
            if proc.poll() is None:
                proc.terminate()
            raise ValueError("Startup failed. Inspect service logs " + n)
        print(n, "127.0.0.1", spec["port"])
