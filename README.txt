STOCK SWING ANALYZER
Install Python 3.11 or 3.12 from python.org, then extract this ZIP.
Windows: double-click Start_Windows.bat (install Python launcher when installing Python).
Mac/Linux: open Terminal in the extracted folder and run bash Start_Mac_Linux.sh.
The first run installs dependencies. Keep the terminal open. Browser opens at http://localhost:8501.
Enter ticker, dates and window in sidebar. Default window is five sessions on each side.
Examples: CRDO, IREN, SNAP, NVDA, BTC-USD, ^GSPC, GC=F.
Select total or weekly labels, calendar or equal spacing. Hover for details. Download Excel, CSV or HTML.
Use optional CSV with Date, High, Low, Close columns if Yahoo is unavailable. Include extra sessions before and after the selected period for confirmation.
Stop with Ctrl+C in terminal. Restart using same launcher.
No API key needed. Internet needed for installation and Yahoo data. Data availability is not guaranteed. Current-day Yahoo candle is excluded conservatively. CSV is assumed to contain completed candles. Recent extrema without enough later sessions are excluded. Historical analysis only.
