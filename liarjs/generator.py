#!/usr/bin/env python3
"""Biometric pointer generator + OS-level injection, for calibration against the repo's own detectors.

Replaces the minimum-jerk + i.i.d. Gaussian jitter model of measurement/attackers/e_smooth.py, which
measurement/kinematics.py flags at 35% (1-D logistic bonus) and separates at ROC AUC 0.9985. The four
documented differences, all of them properties of the *trace* rather than of the injection library:

  1. Two-component velocity profile: a primary ballistic impulse (asymmetric bell, rise < fall) plus
     1-3 corrective submovements whose amplitude decays geometrically (Woodworth's law) and whose
     residual error shrinks -- so the endpoint is approached, not arrived at.
  2. Physiological tremor in the 8-12 Hz band, a sum of 2 drifting sinusoids with independently
     time-varying phase and amplitude (linear-plus-random-walk drift), not per-sample i.i.d. noise.
  3. Overshoot and corrective hook calibrated to the Balabit human feature distributions the repo
     already fits against (measurement/kinematics.py:94-112): movements overshoot the target, then a
     reversed submovement pulls back.
  4. Coloured (correlated) drift noise: an Ornstein-Uhlenbeck process on both axes instead of white
     jitter, so the power spectrum falls off like a hand's rather than like a RNG's.

Injection is applied at the OS level through XTest (libXtst via ctypes), not CDP, so
navigator.webdriver is untouched. --emitter uinput writes /dev/uinput frames instead (the header of
that path records what the local compositor did with them).

Usage:
  python3 generator.py --target 900,600 --label g1 --emitter xtest --rate 500 --seed 1
  python3 generator.py --plan-only --label dry
"""
import argparse, ctypes, ctypes.util, math, os, random, struct, time

# ---------------------------------------------------------------- trajectory model
def _bell(tau, a, b):
    """Asymmetric unit-area-ish bell on [0,1]: rise with exponent a, fall with b (a<b => faster rise)."""
    sk = a / (a + b)
    x = tau / sk if tau < sk else (1 - tau) / (1 - sk)
    return max(0.0, x) ** (a if tau < sk else b)


class Generator:
    """Physiological point-to-click generator. All parameters in SI-ish units (s, px)."""

    def __init__(self, seed=0, rate=500.0, tremor_hz=(8.0, 12.0), tremor_px=(0.35, 1.10),
                 ou_theta=6.0, ou_sigma=0.9, overshoot=(0.03, 0.12), correctives=(1, 3)):
        self.rng = random.Random(seed)
        self.rate = rate
        # 2 tremor components with drifting phase/amplitude -> time-varying, narrow-band
        self.tr = [{"f": self.rng.uniform(*tremor_hz), "a": self.rng.uniform(*tremor_px),
                    "ph": self.rng.uniform(0, 2 * math.pi), "dph": 0.0, "da": 0.0} for _ in range(2)]
        self.ou_theta, self.ou_sigma = ou_theta, ou_sigma
        self.overshoot, self.correctives = overshoot, correctives

    def _tremor(self, dt):
        v = 0.0
        for c in self.tr:  # random-walk on phase and amplitude = non-stationary, unlike a fixed sine
            c["dph"] += self.rng.gauss(0, 0.35) * dt
            c["da"] += self.rng.gauss(0, 0.05) * dt
            c["ph"] += 2 * math.pi * c["f"] * dt + c["dph"]
            v += (c["a"] + c["da"]) * math.sin(c["ph"])
        return v

    def _ou(self, state, dt):
        """Ornstein-Uhlenbeck drift: correlated noise, not white."""
        for i in (0, 1):
            state[i] += -self.ou_theta * state[i] * dt + self.ou_sigma * math.sqrt(dt) * self.rng.gauss(0, 1)
        return state

    def plan(self, p0, p1, duration=None):
        """Returns [(t_offset_s, x, y), ...] at self.rate, plus the dwell before the press.

        Position is the integral of the asymmetric velocity profile, so it rises monotonically
        0 -> 1 (an out-and-back reading of the bell is the bug this replaced: planned straightness
        came out ~0.04, i.e. the pointer was being planned to return to where it started).
        """
        rng = self.rng
        d = math.dist(p0, p1)
        if duration is None:  # Fitts'-law duration (index of difficulty in bits), as in e_smooth.py
            duration = (0.2 + 0.1 * math.log2(1 + d / 30)) * rng.uniform(0.85, 1.15)
        n = max(3, int(duration * self.rate))
        dt = duration / n
        ux, uy = ((p1[0] - p0[0]) / d, (p1[1] - p0[1]) / d) if d else (0.0, 0.0)
        # velocity profile (asymmetric: peak in the first third) -> monotone position profile
        v = [_bell(i / n, 0.55, 1.0) for i in range(n + 1)]
        tot = sum(v) or 1.0
        s_cum, acc = [], 0.0
        for vi in v:
            acc += vi / tot
            s_cum.append(acc)
        # geometry: lateral bow (handedness) + overshoot along the motion axis, then corrective
        # submovements that bring the hand back. Woodworth: total correction ~= the overshoot, so the
        # residual endpoint error is a few percent, not 1.7x the overshoot (which is what a plain
        # geometric decay of the correction amplitude produced).
        bow = rng.gauss(0, 0.045) * d
        over = rng.uniform(*self.overshoot) * (1 if rng.random() < 0.5 else -1)
        k_corr = rng.randint(*self.correctives)
        corr_at = sorted(rng.uniform(0.55, 0.95) for _ in range(k_corr))
        wts = [0.65 ** i for i in range(k_corr)]
        scale = 0.97 / sum(wts)
        corr_amp = [-over * w * scale * rng.uniform(0.85, 1.15) for w in wts]
        corr_win = [rng.uniform(0.12, 0.22) for _ in range(k_corr)]
        over_win = rng.uniform(0.10, 0.20)
        ou = [0.0, 0.0]
        pts = []
        for i in range(n + 1):
            tau = i / n
            s = s_cum[i]
            uo = min(1.0, max(0.0, (tau - 0.5) / over_win))       # overshoot: time-extended too
            s += over * (3 * uo * uo - 2 * uo ** 3)
            for ca, dur, camp in zip(corr_at, corr_win, corr_amp):
                u = min(1.0, (tau - ca) / dur) if tau > ca else 0.0
                s += camp * (3 * u * u - 2 * u ** 3)   # smooth 0->1 ease, C1 at both ends
            ou = self._ou(ou, dt)
            tr = self._tremor(dt)
            lat = bow * math.sin(math.pi * min(1.0, s))
            x = p0[0] + s * (p1[0] - p0[0]) - uy * lat + ou[0] + tr * ux * 0.3
            y = p0[1] + s * (p1[1] - p0[1]) + ux * lat + ou[1] + tr * uy * 0.3
            pts.append((i * dt, x, y))
        # settle: hold where the hand actually stopped (the overshoot-corrected end), with bounded
        # tremor around that point. Anchoring on p1 instead snapped the last sample 65 px back.
        dwell = rng.uniform(0.10, 0.28)
        ax, ay = pts[-1][1], pts[-1][2]
        for j in range(1, int(dwell * self.rate) + 1):
            ou = self._ou(ou, dt)
            tr = self._tremor(dt)
            pts.append(((n + j) * dt, ax + ou[0] + tr * 0.4, ay + ou[1] + tr * 0.4))
        return pts, dwell


# ---------------------------------------------------------------- emitters (OS level only)
class XTest:
    """libXtst XTestFakeMotionEvent: indistinguishable from a real X pointer at the protocol level."""

    def __init__(self):
        ctypes.util.find_library("X11") or (_ for _ in ()).throw(RuntimeError("libX11 not found"))
        self.x11 = ctypes.CDLL(ctypes.util.find_library("X11"))
        xtst = ctypes.util.find_library("Xtst") or (_ for _ in ()).throw(RuntimeError("libXtst not found"))
        self.xtst = ctypes.CDLL(xtst)
        self.x11.XOpenDisplay.restype = ctypes.c_void_p
        self.dpy = self.x11.XOpenDisplay(os.environ.get("DISPLAY", ":0").encode())
        if not self.dpy:
            raise RuntimeError("cannot open DISPLAY")
        self.xtst.XTestFakeMotionEvent.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_ulong]
        self.xtst.XTestFakeButtonEvent.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_int, ctypes.c_ulong]

    def move(self, x, y):
        self.xtst.XTestFakeMotionEvent(self.dpy, -1, int(round(x)), int(round(y)), 0)
        self.x11.XFlush(self.dpy)

    def click(self, button=1):
        self.xtst.XTestFakeButtonEvent(self.dpy, button, 1, 0)
        self.xtst.XTestFakeButtonEvent(self.dpy, button, 0, 0)
        self.x11.XFlush(self.dpy)


class UinputMouse:
    """Relative-motion virtual mouse on /dev/uinput, with sub-pixel accumulation."""

    UI_DEV_CREATE, UI_DEV_DESTROY = 0x5501, 0x5502
    UI_SET_EVBIT, UI_SET_KEYBIT, UI_SET_RELBIT = 0x40045564, 0x40045565, 0x40045566
    EV_SYN, EV_KEY, EV_REL, REL_X, REL_Y, BTN_LEFT = 0x00, 0x01, 0x02, 0x00, 0x01, 0x110

    class _IE(ctypes.Structure):
        _fields_ = [("tv_sec", ctypes.c_long), ("tv_usec", ctypes.c_long), ("type", ctypes.c_ushort),
                    ("code", ctypes.c_ushort), ("value", ctypes.c_int)]

    class _UD(ctypes.Structure):
        _fields_ = [("name", ctypes.c_char * 80), ("id_bustype", ctypes.c_uint16), ("id_vendor", ctypes.c_uint16),
                    ("id_product", ctypes.c_uint16), ("id_version", ctypes.c_uint16), ("ff_effects_max", ctypes.c_uint32),
                    ("absmax", ctypes.c_int32 * 64), ("absmin", ctypes.c_int32 * 64),
                    ("absfuzz", ctypes.c_int32 * 64), ("absflat", ctypes.c_int32 * 64)]

    def __init__(self):
        import fcntl
        self.fcntl = fcntl
        self.fd = os.open("/dev/uinput", os.O_WRONLY | os.O_NONBLOCK)
        fcntl.ioctl(self.fd, self.UI_SET_EVBIT, self.EV_REL)
        for c in (self.REL_X, self.REL_Y):
            fcntl.ioctl(self.fd, self.UI_SET_RELBIT, c)
        fcntl.ioctl(self.fd, self.UI_SET_EVBIT, self.EV_KEY)
        fcntl.ioctl(self.fd, self.UI_SET_KEYBIT, self.BTN_LEFT)
        d = self._UD(); d.name = b"liarjs-gen"; d.id_bustype = 0x03; d.id_vendor = 0x1234; d.id_product = 0x5678
        os.write(self.fd, bytes(d)); fcntl.ioctl(self.fd, self.UI_DEV_CREATE)
        self.acc = [0.0, 0.0]
        self.last = [0.0, 0.0]

    def _emit(self, t, c, v):
        os.write(self.fd, bytes(self._IE(0, 0, t, c, v)))

    def move(self, x, y):
        self.acc[0] += x - self.last[0]; self.acc[1] += y - self.last[1]
        dx, dy = int(self.acc[0]), int(self.acc[1])
        self.last[0] += dx; self.last[1] += dy; self.acc[0] -= dx; self.acc[1] -= dy
        if dx or dy:
            if dx: self._emit(self.EV_REL, self.REL_X, dx)
            if dy: self._emit(self.EV_REL, self.REL_Y, dy)
            self._emit(self.EV_SYN, 0, 0)

    def click(self, button=1):
        self._emit(self.EV_KEY, self.BTN_LEFT, 1); self._emit(self.EV_SYN, 0, 0)
        self._emit(self.EV_KEY, self.BTN_LEFT, 0); self._emit(self.EV_SYN, 0, 0)

    def close(self):
        self.fcntl.ioctl(self.fd, self.UI_DEV_DESTROY); os.close(self.fd)


def cursor_pos():
    import subprocess
    kv = dict(l.split("=") for l in subprocess.run(["xdotool", "getmouselocation", "--shell"],
              capture_output=True, text=True).stdout.split())
    return float(kv["X"]), float(kv["Y"])


def drive(gen, target, emitter, rate=None):
    """One point-to-click movement with the chosen emitter; returns (n_events, duration_s)."""
    rate = rate or gen.rate
    p0 = cursor_pos()
    pts, dwell = gen.plan(p0, target)
    t0 = time.perf_counter()
    for (t, x, y) in pts:
        emitter.move(x, y)
        # absolute schedule so scheduler jitter does not accumulate into the trace timing
        dt = t - (time.perf_counter() - t0)
        if dt > 0:
            time.sleep(dt)
    emitter.click()
    return len(pts), time.perf_counter() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", default=None, help="x,y in screen pixels")
    ap.add_argument("--emitter", choices=["xtest", "uinput"], default="xtest")
    ap.add_argument("--rate", type=float, default=500.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--label", default="gen")
    ap.add_argument("--plan-only", action="store_true")
    ap.add_argument("--moves", type=int, default=1)
    a = ap.parse_args()
    gen = Generator(seed=a.seed, rate=a.rate)
    if a.plan_only:
        pts, dwell = gen.plan((100.0, 100.0), (900.0, 600.0))
        import numpy as np
        arr = np.array([(p[1], p[2]) for p in pts])
        sp = np.hypot(*np.diff(arr, axis=0).T) * a.rate
        print(f"plan: {len(pts)} samples, {pts[-1][0]:.3f}s, dwell {dwell:.3f}s")
        print(f"peak speed {sp.max():.0f} px/s at t={pts[1:][int(sp.argmax())][0]:.3f}s (fraction {sp.argmax()/len(sp):.2f})")
        print(f"tremor band check: {[round(c['f'],2) for c in gen.tr]} Hz, amplitudes {[round(c['a'],2) for c in gen.tr]} px")
        return
    tgt = tuple(float(v) for v in (a.target or "900,600").split(","))
    em = XTest() if a.emitter == "xtest" else UinputMouse()
    for i in range(a.moves):
        n, dur = drive(gen, tgt, em, a.rate)
        print(f"move {i}: {n} samples in {dur:.3f}s via {a.emitter} -> {tgt}  label={a.label}", flush=True)
        time.sleep(gen.rng.uniform(0.25, 0.6))
    if isinstance(em, UinputMouse):
        em.close()


if __name__ == "__main__":
    main()
