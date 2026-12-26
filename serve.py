"""Run Smart Scroll Video on this computer only: http://localhost:8760"""
import http.server, pathlib, threading, time, functools, sys, webbrowser
import update
HERE = pathlib.Path(__file__).parent
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache"); self.send_header("Referrer-Policy", "strict-origin-when-cross-origin"); super().end_headers()
    def log_message(self, *a): pass
def keep_fresh():
    while True:
        f = HERE/"videos.json"
        if not f.exists() or time.time() - f.stat().st_mtime > 3*3600:
            try: update.update()
            except (Exception, SystemExit) as e: print("Could not refresh videos:", e)
        time.sleep(900)
if __name__ == "__main__":
    try:
        s = http.server.ThreadingHTTPServer(("127.0.0.1", 8760), functools.partial(H, directory=str(HERE)))
    except OSError:
        print("Smart Scroll Video is already running at http://localhost:8760")
        if "--open" in sys.argv: webbrowser.open("http://localhost:8760")
        sys.exit()
    threading.Thread(target=keep_fresh, daemon=True).start()
    print("Smart Scroll Video is running at http://localhost:8760  (close this window to stop it)")
    if "--open" in sys.argv: webbrowser.open("http://localhost:8760")
    s.serve_forever()
