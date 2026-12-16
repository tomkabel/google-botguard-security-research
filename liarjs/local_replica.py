#!/usr/bin/env python3
"""Local LiarJS-challenge replica for 127.0.0.1/loopback use only -- an isolated reimplementation.

Ethics: this server binds 127.0.0.1 and serves a *local* page whose only purpose is to capture
pointer telemetry for detector/generator calibration. It is not a copy of anything on liarjs.dev:
the remote challenge's internals were not inspected (see ../README.md, "Scope and limits").

The page captures, for every pointer event the browser dispatches:
  * `pointerrawupdate` and `pointermove` separately, so the raw and the coalesced streams can be
    compared instead of conflated;
  * `getCoalescedEvents()` -- how many samples Chrome batched into one dispatched event, each
    sample's own timestamp and coordinates, i.e. the sub-event structure that a synthesized
    pointer stream usually fails to produce;
  * per-sample inter-event Δt, instantaneous speed and heading change (curvature);
  * device-class attributes: maxTouchPoints, (any-pointer: coarse), (pointer: fine), (hover: hover),
    pointerType per event.

Traces land as JSONL under ../traces/<label>.jsonl, one line per event batch.

Usage:  python3 local_replica.py [--port 8801] [--traces DIR]
        open http://127.0.0.1:8801/liarjs-challenge?label=<label>
"""
import argparse, json, os, threading, time, urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
TRACES = os.path.join(HERE, "traces")
_lock = threading.Lock()

TELEMETRY = r"""
<script>
const Q = new URLSearchParams(location.search);
const LABEL = Q.get('label') || 'anon';
const T0 = performance.now();
const SID = Math.random().toString(36).slice(2) + Date.now().toString(36);  // one id per page load
const raw = [], disp = [];
const dc = {
  maxTouchPoints: navigator.maxTouchPoints,
  coarse: matchMedia('(any-pointer: coarse)').matches,
  fine:   matchMedia('(pointer: fine)').matches,
  hover:  matchMedia('(hover: hover)').matches,
  inner:  [innerWidth, innerHeight], dpr: devicePixelRatio,
  ua: navigator.userAgent, languages: navigator.languages,
};
function flush() {
  const body = JSON.stringify({label: LABEL, sid: SID, deviceClass: dc, raw: raw.splice(0), disp: disp.splice(0),
                               t: performance.now() - T0});
  navigator.sendBeacon ? navigator.sendBeacon('/telemetry', body) : fetch('/telemetry', {method:'POST', body});
}
// coalesced samples of one dispatched event, each with its own timeStamp
function samples(e) {
  const c = e.getCoalescedEvents ? e.getCoalescedEvents() : [];
  const list = c.length ? c : [e];
  return list.map(s => [ +(s.timeStamp.toFixed(2)), Math.round(s.clientX*100)/100, Math.round(s.clientY*100)/100 ]);
}
addEventListener('pointerrawupdate', e => {
  raw.push({ t: +(e.timeStamp.toFixed(2)), x: e.clientX, y: e.clientY, n: samples(e).length });
}, {passive:true});
addEventListener('pointermove', e => {
  const ss = samples(e);
  const prev = disp.length ? disp[disp.length-1] : null;
  const p0 = prev ? prev.coalesced[prev.coalesced.length-1] : null;
  const dt = p0 ? ss.map(s => +(s[0]-p0[0]).toFixed(3)) : [];
  disp.push({ t: +(e.timeStamp.toFixed(2)), x: e.clientX, y: e.clientY, button: e.buttons,
              pointerType: e.pointerType, pressure: e.pressure, tw: e.width, th: e.height,
              coalesced: ss, dt_ms: dt, n: ss.length,
              rawCount: (e.getCoalescedEvents ? 0 : -1) });
}, {passive:true});
addEventListener('pointerdown', e => { disp.push({t:+(e.timeStamp.toFixed(2)), x:e.clientX, y:e.clientY, down:1}); });
addEventListener('pointerup',   e => { disp.push({t:+(e.timeStamp.toFixed(2)), x:e.clientX, y:e.clientY, up:1}); setTimeout(flush, 150); });
addEventListener('pointerout',  flush);
addEventListener('pagehide',    flush);
setInterval(flush, 5000);
</script>"""

PAGE = """<!doctype html><html><head><meta charset=utf-8><title>liarjs local challenge replica</title>
<style>body{font:15px system-ui,sans-serif;margin:0;background:#111;color:#eee}
#wrap{position:relative;height:100vh}
#box{position:absolute;width:120px;height:120px;border-radius:50%;background:#2b6;opacity:.85;
     transition:background .15s} #box.hit{background:#fb3}
#stat{position:absolute;left:16px;top:12px;font:13px ui-monospace,monospace;white-space:pre}
</style></head><body>
<div id="wrap">
 <div id="stat">label: %LABEL%
move the pointer across the field, then click the circle
events: 0   coalesced: 0</div>
 <div id="box"></div>
</div>
%BODY%%TELEMETRY%
<script>
const box = document.getElementById('box'), stat = document.getElementById('stat');
let n = 0, co = 0, placed = false;
function place() { // target announced by geometry only (no synthetic event), at a random position
  const w = innerWidth, h = innerHeight;
  const x = 0.15*w + Math.random()*0.6*w, y = 0.25*h + Math.random()*0.5*h;
  box.style.left = x + 'px'; box.style.top = y + 'px'; placed = true;
  window.__target = [Math.round(x+60), Math.round(y+60)];
}
place();
addEventListener('pointermove', e => { n++; co += (e.getCoalescedEvents ? e.getCoalescedEvents().length : 0);
  stat.textContent = `label: %LABEL%\\nmove the pointer across the field, then click the circle\\nevents: ${n}   coalesced: ${co}`; });
box.addEventListener('click', e => { box.classList.add('hit');
  fetch('/hit', {method:'POST', body: JSON.stringify({label: '%LABEL%', x: e.clientX, y: e.clientY,
        trusted: e.isTrusted, t: performance.now()})}); });
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="text/html"):
        b = body.encode()
        self.send_response(code); self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query))
        p = u.path.rstrip("/")
        if p in ("/liarjs-challenge", "/challenge"):
            label = str(q.get("label", "anon"))[:48]
            return self._send(200, PAGE.replace("%LABEL%", label).replace("%BODY%", "").replace("%TELEMETRY%", TELEMETRY))
        if p in ("", "/index"):
            return self._send(200, "<a href='/liarjs-challenge?label=probe'>/liarjs-challenge</a>")
        self._send(404, "not found", "text/plain")

    def do_POST(self):
        n = min(int(self.headers.get("Content-Length", 0) or 0), 1 << 22)
        raw = self.rfile.read(n)
        if self.path == "/telemetry":
            try:
                ev = json.loads(raw)
            except ValueError:
                return self._send(400, "bad json", "text/plain")
            label = str(ev.get("label", "anon"))[:48]
            with _lock, open(os.path.join(TRACES, label + ".jsonl"), "a") as f:
                f.write(json.dumps(ev) + "\n")
            return self._send(204, "")
        if self.path == "/hit":
            with _lock, open(os.path.join(TRACES, "hits.jsonl"), "a") as f:
                f.write(raw.decode(errors="replace") + "\n")
            return self._send(204, "")
        self._send(404, "not found", "text/plain")

    def log_message(self, *a):
        pass


def main():
    global TRACES
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8801)
    ap.add_argument("--traces", default=TRACES)
    a = ap.parse_args()
    TRACES = a.traces
    os.makedirs(TRACES, exist_ok=True)
    srv = HTTPServer(("127.0.0.1", a.port), H)  # loopback only, deliberately
    print(f"local replica on http://127.0.0.1:{a.port}/liarjs-challenge  traces={TRACES}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
