import ipaddress
import queue
import re
import shutil
import subprocess
import threading
import time
from urllib.parse import urlparse

MAX_THREADS = 2
MAX_CONNECTIONS = 10
MAX_DURATION = 15

def validate_target(raw: str) -> str:
    raw = raw.strip()
    if not raw:
        raise ValueError("Masukkan URL target.")
    parsed = urlparse(raw if "://" in raw else "http://" + raw)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("URL harus menggunakan http:// atau https://.")
    host = parsed.hostname.lower()
    if host == "localhost":
        return raw if "://" in raw else "http://" + raw
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        raise ValueError("Target harus localhost atau alamat IP private/lab.")
    if not (ip.is_loopback or ip.is_private or ip.is_link_local):
        raise ValueError("Target publik diblokir. Gunakan localhost atau IP private/lab.")
    return raw if "://" in raw else "http://" + raw

def check_wrk():
    return shutil.which("wrk")

def probe_status(url: str, timeout: int = 5):
    curl = shutil.which("curl")
    if not curl:
        return None, "curl tidak ditemukan; status HTTP probe dilewati."
    try:
        result = subprocess.run(
            [curl, "-L", "-sS", "-o", "/dev/null", "-w", "%{http_code}",
             "--max-time", str(timeout), url],
            capture_output=True, text=True, timeout=timeout + 2
        )
        code = result.stdout.strip()
        return (int(code) if code.isdigit() else None), result.stderr.strip()
    except Exception as exc:
        return None, str(exc)

def parse_summary(output: str):
    def number(pattern):
        m = re.search(pattern, output, re.MULTILINE)
        return m.group(1).strip() if m else "—"
    return {
        "latency": number(r"^\s*Latency\s+([0-9.]+\w+)"),
        "requests_sec": number(r"^Requests/sec:\s*([0-9.]+)"),
        "transfer_sec": number(r"^Transfer/sec:\s*([0-9.]+\w+)"),
        "non_2xx": number(r"^Non-2xx or 3xx responses:\s*(\d+)"),
        "socket_errors": number(r"^(Socket errors:.*)"),
    }

def run_benchmark(url, threads, connections, duration, on_output, stop_event):
    wrk = check_wrk()
    if not wrk:
        raise RuntimeError("wrk belum terpasang.")
    cmd = [wrk, "-t", str(threads), "-c", str(connections),
           "-d", f"{duration}s", "--timeout", "3s", url]
    proc = subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, bufsize=1
    )
    lines = []
    q = queue.Queue()

    def reader():
        try:
            for line in proc.stdout:
                q.put(line)
        finally:
            q.put(None)

    threading.Thread(target=reader, daemon=True).start()
    ended = False
    try:
        while not ended:
            if stop_event.is_set():
                proc.terminate()
                try:
                    proc.wait(timeout=1.0)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=1.0)
                break
            try:
                line = q.get(timeout=0.1)
            except queue.Empty:
                if proc.poll() is not None:
                    break
                continue
            if line is None:
                ended = True
            else:
                lines.append(line)
                on_output(line)
        if proc.poll() is None:
            proc.wait(timeout=1.0)
        return "".join(lines), stop_event.is_set()
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
