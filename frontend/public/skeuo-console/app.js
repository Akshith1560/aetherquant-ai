"use strict";
(() => {
    const motion = matchMedia("(prefers-reduced-motion: reduce)");
    let frame = 0;
    let t = 0;
    let initialized = false;
    const LEFT = [
        { key: "level", label: "LEVEL", val: 62 },
        { key: "width", label: "WIDTH", val: 48 },
        { key: "drive", label: "DRIVE", val: 38 },
    ];
    const RIGHT = [
        { key: "output", label: "OUTPUT", val: 70 },
        { key: "bias", label: "BIAS", val: 52 },
        { key: "tone", label: "TONE", val: 58 },
    ];
    const BANDS = [
        { label: "Low", val: 55 },
        { label: "Mid", val: 64 },
        { label: "High", val: 46 },
        { label: "Air", val: 58 },
    ];
    const state = {
        level: 62,
        width: 48,
        drive: 38,
        output: 70,
        bias: 52,
        tone: 58,
    };
    const bandVals = BANDS.map((b) => b.val);
    const scope = document.getElementById("scope");
    const ctx = scope.getContext("2d");
    const readout = document.getElementById("readout");
    const adv = document.getElementById("advToggle");
    const hedge = document.getElementById("hedgeToggle");
    function makeDial(container, def) {
        const unit = document.createElement("div");
        unit.className = "dial-unit";
        const knob = document.createElement("div");
        knob.className = "knob";
        knob.tabIndex = 0;
        knob.setAttribute("role", "slider");
        knob.setAttribute("aria-label", def.label);
        knob.setAttribute("aria-valuemin", "0");
        knob.setAttribute("aria-valuemax", "100");
        const lbl = document.createElement("span");
        lbl.className = "dial-lbl";
        lbl.textContent = def.label;
        const val = document.createElement("span");
        val.className = "dial-val";
        unit.append(knob, lbl, val);
        container.appendChild(unit);
        function paint(v) {
            state[def.key] = Math.max(0, Math.min(100, v));
            const deg = -135 + (state[def.key] / 100) * 270;
            knob.style.setProperty("--deg", `${deg}deg`);
            knob.setAttribute("aria-valuenow", String(Math.round(state[def.key])));
            val.textContent = `${Math.round(state[def.key])}%`;
            updateReadout();
        }
        paint(def.val);
        let drag = false, sy = 0, sv = 0;
        knob.addEventListener("pointerdown", (e) => {
            drag = true;
            sy = e.clientY;
            sv = state[def.key];
            knob.setPointerCapture(e.pointerId);
        });
        knob.addEventListener("pointermove", (e) => {
            if (drag)
                paint(sv + (sy - e.clientY) * 0.65);
        });
        knob.addEventListener("lostpointercapture", () => {
            drag = false;
        });
        knob.addEventListener("pointerup", () => {
            drag = false;
        });
        knob.addEventListener("keydown", (e) => {
            if (["ArrowUp", "ArrowRight", "ArrowDown", "ArrowLeft"].includes(e.key))
                e.preventDefault();
            if (e.key === "ArrowUp" || e.key === "ArrowRight")
                paint(state[def.key] + 4);
            if (e.key === "ArrowDown" || e.key === "ArrowLeft")
                paint(state[def.key] - 4);
        });
    }
    const ld = document.getElementById("leftDials");
    const rd = document.getElementById("rightDials");
    LEFT.forEach((d) => makeDial(ld, d));
    RIGHT.forEach((d) => makeDial(rd, d));
    const fb = document.getElementById("faders");
    BANDS.forEach((b, i) => {
        const w = document.createElement("label");
        w.className = "fader";
        w.innerHTML = `<input type="range" min="10" max="100" value="${b.val}"><span>${b.label}</span>`;
        const input = w.querySelector("input");
        input.addEventListener("input", () => {
            bandVals[i] = input.valueAsNumber;
            updateReadout();
        });
        fb.appendChild(w);
    });
    function updateReadout() {
        if (initialized && motion.matches)
            draw();
        const mode = hedge.checked ? "HEDGED" : adv.checked ? "ADVANCED" : "BYPASS";
        readout.textContent = `MODE: ${mode} · LVL ${Math.round(state.level)}`;
    }
    adv.addEventListener("change", updateReadout);
    hedge.addEventListener("change", updateReadout);
    function draw() {
        ctx.clearRect(0, 0, scope.width, scope.height);
        // Subtle graticule
        ctx.strokeStyle = "rgba(148,163,184,.16)";
        ctx.lineWidth = 1;
        for (let x = 40; x < scope.width; x += 48) {
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, scope.height);
            ctx.stroke();
        }
        for (let y = 35; y < scope.height; y += 35) {
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(scope.width, y);
            ctx.stroke();
        }
        const amp = 0.25 + (state.level / 100) * 0.65;
        const freq = 0.015 + (state.width / 100) * 0.025;
        const drive = state.drive / 100;
        // Curve fill
        ctx.beginPath();
        ctx.moveTo(0, scope.height);
        for (let x = 0; x <= scope.width; x += 4) {
            const bIdx = Math.min(3, Math.floor((x / scope.width) * 4));
            const bandBoost = bandVals[bIdx] / 60;
            const base = Math.sin(x * freq + t) * 44 * amp * bandBoost +
                Math.sin(x * freq * 2.1 - t * 1.3) * 18 * drive;
            const y = scope.height * 0.56 - base * (hedge.checked ? 0.62 : 1);
            ctx.lineTo(x, y);
        }
        ctx.lineTo(scope.width, scope.height);
        ctx.closePath();
        ctx.fillStyle = "rgba(239,68,68,.18)";
        ctx.fill();
        // Glowing trace line
        ctx.beginPath();
        for (let x = 0; x <= scope.width; x += 4) {
            const bIdx = Math.min(3, Math.floor((x / scope.width) * 4));
            const bandBoost = bandVals[bIdx] / 60;
            const base = Math.sin(x * freq + t) * 44 * amp * bandBoost +
                Math.sin(x * freq * 2.1 - t * 1.3) * 18 * drive;
            const y = scope.height * 0.56 - base * (hedge.checked ? 0.62 : 1);
            if (x === 0)
                ctx.moveTo(x, y);
            else
                ctx.lineTo(x, y);
        }
        ctx.strokeStyle = hedge.checked ? "#60a5fa" : "#f87171";
        ctx.lineWidth = 2.6;
        ctx.stroke();
        if (!motion.matches && !document.hidden) {
            t += 0.04;
            frame = requestAnimationFrame(draw);
        }
    }
    function syncMotion() {
        cancelAnimationFrame(frame);
        draw();
    }
    motion.addEventListener("change", syncMotion);
    document.addEventListener("visibilitychange", syncMotion);
    updateReadout();
    initialized = true;
    draw();
})();
