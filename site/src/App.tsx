import { useEffect, useRef, useState } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { useGSAP } from "@gsap/react";
import Lenis from "lenis";
import QRCode from "qrcode";

import Aurora from "./components/Aurora";
import SplitText from "./components/SplitText";
import ShinyText from "./components/ShinyText";
import SpotlightCard from "./components/SpotlightCard";
import { site, type Requisite } from "./config";

gsap.registerPlugin(ScrollTrigger, useGSAP);

const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const INK = "#2b1d00";

function useSmoothScroll() {
  useEffect(() => {
    if (reduced()) return;
    const lenis = new Lenis({ lerp: 0.09, smoothWheel: true });
    lenis.on("scroll", ScrollTrigger.update);
    const tick = (t: number) => lenis.raf(t * 1000);
    gsap.ticker.add(tick);
    gsap.ticker.lagSmoothing(0);
    const links = document.querySelectorAll<HTMLAnchorElement>('a[href^="#"]');
    const onClick = (e: Event) => {
      e.preventDefault();
      lenis.scrollTo((e.currentTarget as HTMLAnchorElement).getAttribute("href")!, { offset: -16, duration: 1.4 });
    };
    links.forEach((a) => a.addEventListener("click", onClick));
    return () => {
      links.forEach((a) => a.removeEventListener("click", onClick));
      gsap.ticker.remove(tick);
      lenis.destroy();
    };
  }, []);
}

const fmt = (n: number, dec = 0) => n.toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec });

function Qr({ value }: { value: string }) {
  const [svg, setSvg] = useState("");
  useEffect(() => {
    QRCode.toString(value, { type: "svg", margin: 1, color: { dark: INK, light: "#ffffff" } }).then(setSvg);
  }, [value]);
  return (
    <div
      className="mx-auto w-40 rounded-2xl bg-white p-2 shadow-[0_10px_30px_-10px_rgba(43,29,0,.35)]"
      aria-label="QR code"
      dangerouslySetInnerHTML={{ __html: svg }}
    />
  );
}

function RequisiteCard({ r }: { r: Requisite }) {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    const v = r.value.replace(/\s+/g, "");
    try {
      await navigator.clipboard.writeText(v);
    } catch {
      const t = document.createElement("textarea");
      t.value = v;
      document.body.appendChild(t);
      t.select();
      document.execCommand("copy");
      t.remove();
    }
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };
  const accent = r.accent ?? INK;

  return (
    <SpotlightCard
      className="req-card w-full sm:w-[calc(50%-12px)] lg:w-[calc(33.333%-16px)] rounded-[2rem] p-7 md:p-8 flex flex-col gap-6"
      spotlightColor="rgba(255, 196, 0, 0.45)"
      theme="light"
    >
      <div className="flex items-center gap-4">
        <span className="grid place-items-center size-12 rounded-2xl text-2xl bg-[#ffe55c]" style={{ color: accent }}>
          {r.icon ?? "◆"}
        </span>
        <div>
          <h3 className="text-xl font-bold">{r.title}</h3>
          {r.subtitle && <p className="text-sm text-[#2b1d00]/60">{r.subtitle}</p>}
        </div>
      </div>

      {r.qr && <Qr value={r.value} />}

      <p className="font-mono text-lg md:text-xl break-all tracking-wide">{r.value}</p>
      {r.note && <p className="-mt-2 text-sm text-[#a15c00]">⚠ {r.note}</p>}

      {r.link ? (
        <a href={r.link} target="_blank" rel="noreferrer" className="btn mt-auto">Open →</a>
      ) : (
        <button onClick={copy} className={`btn mt-auto ${copied ? "btn-done" : ""}`}>
          {copied ? "Copied ✓" : "Copy"}
        </button>
      )}
    </SpotlightCard>
  );
}

const FLOATERS = [
  { l: "6%", t: "18%", s: 64, r: -20 },
  { l: "86%", t: "14%", s: 52, r: 25 },
  { l: "12%", t: "72%", s: 44, r: 15 },
  { l: "80%", t: "68%", s: 72, r: -30 },
  { l: "48%", t: "88%", s: 36, r: 40 },
  { l: "30%", t: "8%", s: 32, r: 10 },
  { l: "93%", t: "44%", s: 30, r: -10 },
];

export default function App() {
  const root = useRef<HTMLDivElement>(null);
  useSmoothScroll();

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add("(prefers-reduced-motion: no-preference)", () => {
        gsap.from(".hero-avatar", { scale: 0, rotate: -40, duration: 1.1, ease: "back.out(1.8)", delay: 0.2 });
        gsap.from(".hero-fade", { y: 30, autoAlpha: 0, duration: 1, ease: "power3.out", stagger: 0.12, delay: 0.9 });

        gsap.utils.toArray<HTMLElement>(".floater").forEach((el, i) => {
          gsap.from(el, { scale: 0, autoAlpha: 0, duration: 0.8, ease: "back.out(2)", delay: 0.4 + i * 0.08 });
          gsap.to(el, { y: "+=18", rotation: "+=12", duration: 2 + (i % 3) * 0.6, repeat: -1, yoyo: true, ease: "sine.inOut" });
          gsap.to(el, {
            yPercent: -150 - i * 40, ease: "none",
            scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true },
          });
        });
        gsap.to(".hero-inner", {
          yPercent: 25, autoAlpha: 0.2, ease: "none",
          scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true },
        });

        gsap.utils.toArray<HTMLElement>(".reveal").forEach((el) =>
          gsap.from(el, { y: 60, autoAlpha: 0, duration: 1, ease: "power3.out", scrollTrigger: { trigger: el, start: "top 88%" } })
        );

        gsap.fromTo(".about-word", { opacity: 0.15 }, {
          opacity: 1, stagger: 0.05, ease: "none",
          scrollTrigger: { trigger: ".about", start: "top 70%", end: "center 55%", scrub: true },
        });

        gsap.from(".post", {
          y: 120, rotation: (i) => [-14, 0, 14][i % 3], autoAlpha: 0, duration: 1.1, ease: "power4.out", stagger: 0.12,
          scrollTrigger: { trigger: ".posts", start: "top 75%" },
        });

        gsap.from(".use", {
          scale: 0.8, autoAlpha: 0, duration: 0.8, ease: "back.out(1.7)", stagger: 0.1,
          scrollTrigger: { trigger: ".use-grid", start: "top 80%" },
        });

        gsap.from(".req-card", {
          y: 90, rotateX: -25, autoAlpha: 0, transformPerspective: 900, duration: 1.1, ease: "power4.out", stagger: 0.12,
          scrollTrigger: { trigger: ".req-grid", start: "top 82%" },
        });

        // Marquee, speeds up with scroll velocity
        const tween = gsap.fromTo(".marquee-track", { xPercent: 0 }, { xPercent: -50, duration: 22, ease: "none", repeat: -1 });
        ScrollTrigger.create({
          onUpdate: (self) => {
            const v = Math.min(6, 1 + Math.abs(self.getVelocity()) / 300);
            gsap.to(tween, { timeScale: v, duration: 0.15, overwrite: true, onComplete: () => { gsap.to(tween, { timeScale: 1, duration: 1.2 }); } });
          },
        });
      });

      // Stats count up
      gsap.utils.toArray<HTMLElement>(".stat-num").forEach((el) => {
        const target = parseFloat(el.dataset.v || "0");
        const dec = target % 1 ? 1 : 0;
        const o = { v: 0 };
        gsap.to(o, {
          v: target, duration: reduced() ? 0 : 1.8, ease: "power2.out",
          scrollTrigger: { trigger: el, start: "top 90%", once: true },
          onUpdate: () => { el.textContent = fmt(o.v, dec); },
        });
      });

      if (site.goal.goal > 0) {
        const pct = Math.min(100, (site.goal.raised / site.goal.goal) * 100);
        const o = { v: 0 };
        const c = document.querySelector(".goal-count");
        gsap.to(o, {
          v: site.goal.raised, duration: reduced() ? 0 : 2, ease: "power2.out",
          scrollTrigger: { trigger: ".goal", start: "top 80%", once: true },
          onUpdate: () => { if (c) c.textContent = fmt(o.v); },
        });
        gsap.fromTo(".goal-bar", { width: "0%" }, {
          width: `${Math.max(pct, 2)}%`, duration: reduced() ? 0 : 2, ease: "power2.out",
          scrollTrigger: { trigger: ".goal", start: "top 80%", once: true },
        });
      }
    },
    { scope: root }
  );

  const pct = site.goal.goal > 0 ? Math.min(100, Math.round((site.goal.raised / site.goal.goal) * 100)) : 0;
  const marqueeText = Array(4).fill(site.marquee).join(" ");

  return (
    <div ref={root} className="overflow-x-clip">
      {/* HERO */}
      <section className="hero relative h-svh min-h-[640px] flex items-center justify-center bg-[#ffd21f] overflow-hidden">
        <div className="absolute inset-0 opacity-90">
          <Aurora colorStops={["#fff6b0", "#ffb000", "#ff8a00"]} amplitude={1} blend={0.7} speed={0.5} lightMode />
        </div>
        {FLOATERS.map((f, i) => (
          <span
            key={i}
            aria-hidden
            className="floater absolute select-none pointer-events-none drop-shadow-[0_12px_14px_rgba(120,70,0,.25)]"
            style={{ left: f.l, top: f.t, fontSize: f.s, rotate: `${f.r}deg` }}
          >
            🍌
          </span>
        ))}

        <div className="hero-inner relative z-10 px-6 text-center max-w-4xl">
          <a href={site.instagram} target="_blank" rel="noreferrer" className="hero-avatar inline-block">
            <img
              src={site.avatar}
              alt={site.name}
              className="mx-auto size-28 md:size-32 rounded-full object-cover ring-[6px] ring-white shadow-[0_20px_40px_-12px_rgba(120,70,0,.5)]"
            />
          </a>
          <p className="hero-fade mt-5 font-semibold text-[#2b1d00]/70">@{site.handle}</p>
          <SplitText
            text={site.title}
            tag="h1"
            className="mt-3 text-[clamp(44px,9vw,112px)] font-black tracking-tight leading-[0.92] text-[#2b1d00]"
            splitType="chars"
            effect="pop"
            delay={30}
            duration={0.8}
            trigger="load"
          />
          <p className="hero-fade mt-7 text-lg md:text-xl text-[#2b1d00]/80 max-w-2xl mx-auto">{site.tagline}</p>
          <div className="hero-fade mt-9 flex flex-wrap justify-center gap-3">
            <a href="#donate" className="btn btn-lg">{site.ctaLabel} 🍌</a>
            <a href={site.instagram} target="_blank" rel="noreferrer" className="btn btn-lg btn-ghost">Instagram ↗</a>
          </div>
        </div>
      </section>

      {/* MARQUEE */}
      <div className="relative z-20 -my-6 overflow-hidden py-6">
        <div className="bg-[#2b1d00] text-[#ffd21f] py-5 -rotate-2 scale-110">
          <div className="marquee-track whitespace-nowrap text-3xl md:text-5xl font-black w-max">{marqueeText} {marqueeText}</div>
        </div>
      </div>

      {/* ABOUT */}
      <section className="about px-6 py-28 md:py-40 bg-[#fff8dc]">
        <div className="mx-auto max-w-4xl">
          <p className="reveal mb-6 text-lg font-bold text-[#c27c00]">{site.about.heading}</p>
          <p className="text-3xl md:text-5xl font-extrabold leading-tight">
            {site.about.text.split(" ").map((w, i) => (
              <span key={i} className="about-word">{w} </span>
            ))}
          </p>

          <div className="mt-20 grid gap-6 sm:grid-cols-3">
            {site.stats.map((s, i) => (
              <div key={i} className="reveal rounded-[2rem] bg-white p-7 shadow-[0_10px_40px_-20px_rgba(120,70,0,.35)]">
                <p className="text-5xl md:text-6xl font-black tabular-nums">
                  {s.prefix}<span className="stat-num" data-v={s.value}>{s.value}</span>{s.suffix}
                </p>
                <p className="mt-2 text-[#2b1d00]/60">{s.label}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* POSTS */}
      <section className="posts px-6 py-28 bg-[#ffd21f]">
        <div className="mx-auto max-w-5xl">
          <h2 className="reveal text-center text-4xl md:text-6xl font-black">Fresh from the peel</h2>
          <p className="reveal mt-3 text-center text-[#2b1d00]/70">Latest posts on Instagram</p>
          <div className="mt-14 grid grid-cols-1 sm:grid-cols-3 gap-6 md:gap-8">
            {site.posts.map((p, i) => (
              <a
                key={i}
                href={p.url}
                target="_blank"
                rel="noreferrer"
                className="post group block rounded-[1.75rem] bg-white p-3 shadow-[0_20px_40px_-20px_rgba(120,70,0,.5)] transition-transform hover:-translate-y-2"
              >
                <div className="aspect-[9/14] overflow-hidden rounded-[1.25rem] bg-[#fff2a8]">
                  <img src={p.img} alt="" loading="lazy" className="size-full object-cover transition-transform duration-500 group-hover:scale-105" />
                </div>
                <p className="px-2 pt-3 pb-1 font-semibold">{p.caption}</p>
              </a>
            ))}
          </div>
        </div>
      </section>

      {/* GOAL + USES */}
      <section className="px-6 py-28 bg-[#fff8dc]">
        <div className="mx-auto max-w-5xl">
          {site.goal.goal > 0 && (
            <div className="goal reveal rounded-[2rem] bg-[#2b1d00] text-[#fff8dc] p-8 md:p-12">
              <p className="text-[#ffd21f] font-bold">{site.goal.label}</p>
              <p className="mt-2 text-5xl md:text-7xl font-black tabular-nums">
                {site.goal.currency}<span className="goal-count">0</span>
                <span className="text-[#fff8dc]/40"> / {site.goal.currency}{fmt(site.goal.goal)}</span>
              </p>
              <div className="mt-8 h-4 rounded-full bg-white/10 overflow-hidden">
                <div className="goal-bar h-full rounded-full bg-gradient-to-r from-[#ffe55c] to-[#ff9d00]" />
              </div>
              <p className="mt-3 text-right text-sm text-[#fff8dc]/50">{pct}%</p>
            </div>
          )}

          <h2 className="reveal mt-24 text-4xl md:text-6xl font-black">{site.usesHeading}</h2>
          <div className="use-grid mt-10 grid gap-6 sm:grid-cols-2">
            {site.uses.map((u, i) => (
              <div key={i} className="use rounded-[2rem] bg-white p-8 shadow-[0_10px_40px_-20px_rgba(120,70,0,.35)]">
                <span className="text-5xl">{u.icon}</span>
                <h3 className="mt-4 text-2xl font-bold">{u.title}</h3>
                <p className="mt-2 text-[#2b1d00]/65">{u.text}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* DONATE */}
      <section id="donate" className="px-6 py-28 bg-[#ffd21f]">
        <div className="mx-auto max-w-6xl">
          <h2 className="reveal text-center text-5xl md:text-7xl font-black">
            <ShinyText text="Drop a dollar" color={INK} shineColor="#fff6b0" speed={2.5} />
          </h2>
          <p className="reveal mt-4 text-center text-[#2b1d00]/75">Tap “Copy” and paste it into your bank or wallet app. Any amount works 💛</p>
          <div className="req-grid mt-14 flex flex-wrap justify-center gap-6">
            {site.requisites.map((r, i) => (
              <RequisiteCard key={i} r={r} />
            ))}
          </div>
        </div>
      </section>

      {/* FOOTER */}
      <footer className="bg-[#2b1d00] text-[#fff8dc] px-6 pt-20 pb-12 text-center">
        <p className="reveal text-3xl md:text-5xl font-black">{site.thanks}</p>
        <a href={site.instagram} target="_blank" rel="noreferrer" className="mt-8 inline-block text-[#ffd21f] font-semibold hover:underline">
          @{site.handle} on Instagram ↗
        </a>
        <p className="mt-12 text-xs text-[#fff8dc]/40">© {new Date().getFullYear()} {site.name}</p>
      </footer>
    </div>
  );
}
