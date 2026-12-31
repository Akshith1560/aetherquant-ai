"use strict";
(function () {
    const cv = document.getElementById("chrome-cv"), ctx = cv.getContext("2d");
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const blobs = Array.from({ length: 6 }, (_, i) => ({
        x: 120 + i * 95,
        y: 150,
        r: 38 + (i % 3) * 12,
        ph: i * 1.1,
    }));
    let mx = 360, my = 150, regime = "trend", visc = 48;
    cv.onpointermove = (e) => {
        const r = cv.getBoundingClientRect();
        mx = ((e.clientX - r.left) / r.width) * cv.width;
        my = ((e.clientY - r.top) / r.height) * cv.height;
    };
    const sync = () => {
        const a = +document.getElementById("sl-alloc").value;
        visc = +document.getElementById("sl-visc").value;
        const h = +document.getElementById("sl-hedge").value / 100;
        document.getElementById("v-alloc").textContent = a + "%";
        document.getElementById("v-visc").textContent = String(visc);
        document.getElementById("v-hedge").textContent = h.toFixed(2);
        document.getElementById("m-alpha").textContent =
            "+" + (0.8 + a * 0.03 - h * 0.9).toFixed(2) + "%";
        document.getElementById("m-sharpe").textContent = (1.1 + h * 1.1).toFixed(2);
        document.getElementById("m-dd").textContent =
            "-" + (1.5 + a * 0.055 - h * 2.2).toFixed(2) + "%";
        document.getElementById("alloc-out").textContent =
            `State: ${regime.toUpperCase()} · Exposure ${a}% · Hedge ${h.toFixed(2)}`;
    };
    ["sl-alloc", "sl-visc", "sl-hedge"].forEach((id) => (document.getElementById(id).oninput = sync));
    document.querySelectorAll("[data-regime]").forEach((b) => (b.onclick = () => {
        regime = b.dataset.regime;
        document
            .querySelectorAll("[data-regime]")
            .forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
        sync();
    }));
    function draw(now) {
        const t = now / 1000, spd = regime === "vol" ? 2.2 : regime === "calm" ? 0.5 : 1.1;
        ctx.fillStyle = "#050608";
        ctx.fillRect(0, 0, cv.width, cv.height);
        // Subtle horizon grid
        ctx.strokeStyle = "rgba(255,255,255,.04)";
        for (let y = 30; y < cv.height; y += 30) {
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(cv.width, y);
            ctx.stroke();
        }
        blobs.forEach((b, i) => {
            const tx = i === 0 ? mx : 120 + i * 98 + Math.sin(t * spd + b.ph) * 58;
            const ty = i === 0 ? my : 150 + Math.cos(t * spd * 0.9 + b.ph) * 56;
            const ease = reduced ? 1 : Math.max(0.03, 0.18 - visc * 0.0014);
            b.x += (tx - b.x) * ease;
            b.y += (ty - b.y) * ease;
            const g = ctx.createRadialGradient(b.x - b.r * 0.32, b.y - b.r * 0.34, b.r * 0.08, b.x, b.y, b.r * 1.25);
            g.addColorStop(0, "#ffffff");
            g.addColorStop(0.28, "#d1d5db");
            g.addColorStop(0.55, "#4b5563");
            g.addColorStop(0.8, "#1f2937");
            g.addColorStop(1, "rgba(16,185,129,0)");
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.arc(b.x, b.y, b.r * 1.2, 0, Math.PI * 2);
            ctx.fill();
            ctx.strokeStyle = i % 2 ? "rgba(16,185,129,.45)" : "rgba(244,63,94,.35)";
            ctx.lineWidth = 1.2;
            ctx.beginPath();
            ctx.arc(b.x, b.y, b.r * 0.92, 0, Math.PI * 2);
            ctx.stroke();
        });
        requestAnimationFrame(draw);
    }
    sync();
    requestAnimationFrame(draw);
})();
