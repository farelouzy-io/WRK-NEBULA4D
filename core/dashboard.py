import threading
import time
from datetime import datetime

import pandas as pd
import psutil
import streamlit as st

from core.engine import (
    validate_target, check_wrk, probe_status, run_benchmark,
    parse_summary, MAX_THREADS, MAX_CONNECTIONS, MAX_DURATION
)
from core.store import save_run, history

ACTIVE = {"lock": threading.Lock(), "run": None}

def metric(label, value):
    st.metric(label, value)

def launch_benchmark(url, threads, connections, duration):
    stop_event = threading.Event()
    run = {
        "running": True, "stop_event": stop_event, "logs": [],
        "summary": {}, "chart": [], "status": None, "target": url,
        "started": time.time(), "stopped": False, "error": None,
    }
    with ACTIVE["lock"]:
        ACTIVE["run"] = run

    def worker():
        try:
            status, probe_error = probe_status(url)
            run["status"] = status
            run["logs"].append(f"[HTTP probe] status={status or 'unknown'}\\n")
            if probe_error:
                run["logs"].append(f"[probe note] {probe_error}\\n")

            def on_line(line):
                run["logs"].append(line)
                elapsed = round(time.time() - run["started"], 1)
                run["chart"].append({
                    "seconds": elapsed,
                    "CPU %": psutil.cpu_percent(interval=None),
                    "RAM %": psutil.virtual_memory().percent,
                })
                run["chart"] = run["chart"][-120:]

            output, stopped = run_benchmark(
                url, threads, connections, duration, on_line, stop_event
            )
            run["summary"] = parse_summary(output)
            run["stopped"] = stopped
            save_run(url, threads, connections, duration, run["summary"], stopped)
        except Exception as exc:
            run["error"] = str(exc)
            run["logs"].append(f"[error] {exc}\\n")
        finally:
            run["running"] = False

    threading.Thread(target=worker, daemon=True).start()

def current_run():
    with ACTIVE["lock"]:
        return ACTIVE["run"]

def render_sidebar():
    with st.sidebar:
        st.markdown("## NEBULA4DEEP")
        st.caption("WRK LOCAL BENCHMARK")
        page = st.radio(
            "NAVIGATION",
            ["Overview", "Benchmark", "History", "Settings"],
            label_visibility="collapsed"
        )
        st.divider()
        st.caption("ENGINE")
        st.write("WRK:", "Available" if check_wrk() else "Not installed")
        st.caption("DASHBOARD")
        st.code("127.0.0.1:8000", language=None)
        st.caption("LOCAL LAB EDITION")
    return page

def render_app():
    page = render_sidebar()
    st.markdown("# WRK - NEBULA4DEEP")
    st.caption("Infrastructure benchmark console · Local / private lab only")
    if page == "Overview":
        render_overview()
    elif page == "Benchmark":
        render_benchmark()
    elif page == "History":
        render_history()
    else:
        render_settings()

def render_overview():
    run = current_run() or {}
    summary = run.get("summary", {})
    a,b,c,d = st.columns(4)
    with a: metric("LATENCY", summary.get("latency", "—"))
    with b: metric("REQUESTS / SEC", summary.get("requests_sec", "—"))
    with c: metric("THROUGHPUT", summary.get("transfer_sec", "—"))
    with d: metric("HTTP PROBE", str(run.get("status") or "—"))
    st.markdown("### Live performance")
    chart = run.get("chart", [])
    if chart:
        st.line_chart(pd.DataFrame(chart).set_index("seconds"))
    else:
        st.info("Belum ada data grafik. Jalankan benchmark dari menu Benchmark.")
    st.markdown("### Latest terminal output")
    st.code("".join(run.get("logs", [])[-18:]) or "Waiting for benchmark output...", language="text")
    st.caption("HTTP probe adalah pemeriksaan terpisah. Ringkasan WRK standar tidak memisahkan jumlah setiap kode HTTP.")

def render_benchmark():
    st.markdown("### Benchmark configuration")
    if not check_wrk():
        st.error("WRK tidak ditemukan. Install: sudo apt install wrk curl -y (Kali) atau apk add wrk curl (Alpine).")
        return
    run = current_run() or {}
    active = run.get("running", False)

    with st.form("benchmark_form"):
        target = st.text_input("Target URL", placeholder="http://127.0.0.1:5000/")
        x,y,z = st.columns(3)
        with x: threads = st.number_input("Threads", 1, MAX_THREADS, 1)
        with y: connections = st.number_input("Connections", 1, MAX_CONNECTIONS, 2)
        with z: duration = st.number_input("Duration (seconds)", 1, MAX_DURATION, 5)
        st.caption(f"Hard caps: {MAX_THREADS} threads · {MAX_CONNECTIONS} connections · {MAX_DURATION}s.")
        submitted = st.form_submit_button("RUN BENCHMARK", type="primary", use_container_width=True)

    if submitted:
        if active:
            st.warning("Benchmark masih berjalan.")
        else:
            try:
                url = validate_target(target)
                launch_benchmark(url, int(threads), int(connections), int(duration))
                st.success("Benchmark dimulai.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

    @st.fragment(run_every="700ms")
    def live_controls():
        current = current_run() or {}
        running = current.get("running", False)
        left, right = st.columns([1,1])
        with left:
            st.markdown("**ENGINE STATUS**")
            st.success("RUNNING") if running else st.info("IDLE")
        with right:
            if st.button("STOP RUNNING", type="secondary", use_container_width=True, disabled=not running):
                current["stop_event"].set()
                st.warning("Stop requested — WRK process is terminating.")
        if current.get("error"):
            st.error(current["error"])
        if current.get("stopped"):
            st.warning("Benchmark dihentikan.")
        elif current and not running and current.get("summary"):
            st.success("Benchmark selesai.")
        logs = current.get("logs", [])
        st.markdown("### Live terminal output")
        st.code("".join(logs[-35:]) or "No output yet.", language="text")
        st.markdown("### Live performance graph")
        chart = current.get("chart", [])
        if chart:
            st.line_chart(pd.DataFrame(chart).set_index("seconds"))
        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory().percent
        a,b = st.columns(2)
        a.metric("System CPU", f"{cpu:.1f}%")
        b.metric("System RAM", f"{ram:.1f}%")
    live_controls()

def render_history():
    st.markdown("### Benchmark history")
    rows = history()
    if not rows:
        st.info("Belum ada riwayat benchmark.")
        return
    columns = ["ID","Date","Target","Threads","Connections","Duration","Latency","Req/sec","Transfer/sec","Non-2xx/3xx","Stopped"]
    df = pd.DataFrame(rows, columns=columns)
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("EXPORT CSV", df.to_csv(index=False), "nebula4deep-history.csv", "text/csv")

def render_settings():
    st.markdown("### Safety & environment")
    st.info("Target dibatasi ke localhost, loopback, link-local, atau IP private. Hostname publik diblokir.")
    st.write({
        "Maximum threads": MAX_THREADS,
        "Maximum connections": MAX_CONNECTIONS,
        "Maximum duration": f"{MAX_DURATION}s",
        "Stop behavior": "Immediate terminate, then kill fallback",
        "Protection profile": "Balanced with conservative hard caps",
        "Dashboard bind": "127.0.0.1",
        "Database": "SQLite"
    })
    st.markdown("### Install commands")
    st.code("sudo apt update && sudo apt install wrk curl -y", language="bash")
    st.code("apk add wrk curl", language="bash")
