# WRK - NEBULA4DEEP

A local web dashboard for running **bounded WRK benchmarks** against localhost and private lab targets.

### Technologies Behind NEBULA4DEEP

<p align="left">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite" />
  <img src="https://img.shields.io/badge/WRK-Load%20Testing-orange?style=for-the-badge" alt="WRK" />
  <img src="https://img.shields.io/badge/Kali_Linux-557C94?style=for-the-badge&logo=kalilinux&logoColor=white" alt="Kali Linux" />
  <img src="https://img.shields.io/badge/Alpine_Linux-0D597F?style=for-the-badge&logo=alpinelinux&logoColor=white" alt="Alpine Linux" />
  <img src="https://img.shields.io/badge/cURL-073551?style=for-the-badge&logo=curl&logoColor=white" alt="cURL" />
</p>

## Features
- Latency, requests/sec and throughput summary
- Separate HTTP status probe using `curl`
- Terminal output panel
- SQLite benchmark history and CSV export
- CPU/RAM snapshot and performance chart
- Immediate STOP request with terminate/kill fallback
- Conservative safety caps: 2 threads, 10 connections, 15 seconds
- Public internet hostnames and public IP targets are blocked

> This is a local/private-lab tool. It is not designed for load testing public websites or third-party infrastructure.

### Disclaimer
This tool is developed and provided for educational purposes, authorized performance testing, and legitimate infrastructure benchmarking only.

The author (Farelouzy) assumes no responsibility or liability for any misuse, abuse, damage, disruption, or loss resulting from the use of this software.

Users are solely responsible for how they install, configure, and operate this tool. Any use against systems, servers, networks, or services without proper authorization is strictly prohibited and is entirely at the user's own risk.

By using this software, you acknowledge and agree that:

- You are responsible for ensuring that you have explicit authorization to test the target infrastructure.
- You must comply with all applicable laws, regulations, and service policies.
- You must not use this tool to conduct unauthorized stress testing, denial-of-service attacks, or any activity intended to disrupt the availability of third-party services.
- The author is not responsible for any direct or indirect consequences arising from the use or misuse of this software.
- You assume all risks associated with running this tool, including potential system instability, excessive resource consumption, or service interruption.

USE AT YOUR OWN RISK.

The author reserves the right to modify, restrict, or discontinue this software at any time. No guarantees or warranties are provided regarding its functionality, reliability, or suitability for any particular purpose.

## Requirements
- Python 3.9+
- WRK
- curl

### Kali Linux
```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip wrk curl -y
```

### Alpine Linux
```bash
apk update
apk add python3 py3-pip py3-virtualenv wrk curl
```

## Install
```bash
git clone https://github.com/farelouzy-io/WRK-NEBULA4D.git
cd WRK-NEBULA4D
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Alpine, if virtual environment creation is unavailable, install the distribution's venv package first. Avoid installing Python packages into the system interpreter.

## Run
```bash
streamlit run main.py --server.address 127.0.0.1 --server.port 8000 --browser.gatherUsageStats false
```

Open:
`http://127.0.0.1:8000`

## Safety notes
- The dashboard binds to loopback only; it is not exposed to the LAN.
- Target validation permits localhost and private/link-local IP addresses only.
- Hard caps are applied regardless of UI input.
- STOP terminates the WRK child process; it does not shut down the dashboard.
- CPU/RAM figures are monitoring snapshots, not a guaranteed OS-level resource quota.
- WRK's standard summary reports non-2xx/3xx totals, not per-code HTTP counts. The displayed HTTP status is a separate single-request probe.
- Run only against systems you own or are explicitly authorized to test.

## Project structure
```text
WRK-NEBULA4D/
├── main.py
├── core/
│   ├── dashboard.py
│   ├── engine.py
│   └── store.py
├── database/
├── requirements.txt
└── README.md
```
## Author

**Farelouzy**  
GitHub: [@farelouzy-io](https://github.com/farelouzy-io)
Instagram: [@nebula4deep](https://instagram.com/nebula4deep)

## License
MIT License. See `LICENSE`.

---

<div align="center">

**Built for educational security testing.**

</div>
