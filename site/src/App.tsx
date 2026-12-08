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

function useSmoothScroll() {
  useEffect(() => {
    if (reduced()) return;
    const lenis = new Lenis({ lerp: 0.09, smoothWheel: true });
    lenis.on("scroll", ScrollTrigger.update);
    const tick = (t: number) => lenis.raf(t * 1000);
    gsap.ticker.add(tick);
    gsap.ticker.lagSmoothing(0);
    document.querySelectorAll<HTMLAnchorElement>('a[href^="#"]').forEach((a) =>
      a.addEventListener("click", (e) => {
        e.preventDefault();
        lenis.scrollTo(a.getAttribute("href")!, { offset: -24, duration: 1.4 });
      })
    );
    return () => {
      gsap.ticker.remove(tick);
      lenis.destroy();
    };
  }, []);
}

function fmt(n: number) {
  return Math.round(n).toLocaleString("ru-RU");
}

function Qr({ value, color }: { value: string; color: string }) {
  const [svg, setSvg] = useState("");
  useEffect(() => {
    QRCode.toString(value, { type: "svg", margin: 1, color: { dark: "#05050a", light: "#ffffff" } }).then(setSvg);
  }, [value]);
  return (
    <div
      className="mx-auto w-40 rounded-2xl bg-white p-2"
      style={{ boxShadow: `0 0 40px ${color}55` }}
      aria-label="QR-код адреса"
      dangerouslySetInnerHTML={{ __html: svg }}
    />
  );
}

function RequisiteCard({ r }: { r: Requisite }) {
  const [copied, setCopied] = useState(false);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(r.value.replace(/\s+/g, ""));
    } catch {
      const t = document.createElement("textarea");
      t.value = r.value;
      document.body.appendChild(t);
      t.select();
      document.execCommand("copy");
      t.remove();
    }
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const accent = r.accent ?? "#7c5cff";
  return (
    <SpotlightCard
      className="req-card w-full sm:w-[calc(50%-12px)] lg:w-[calc(33.333%-16px)] rounded-3xl p-7 md:p-8 flex flex-col gap-6 min-h-[240px]"
      spotlightColor={`${accent}55`}
      theme="dark"
    >
      <div className="flex items-center gap-4">
        <span
          className="grid place-items-center size-12 rounded-2xl text-2xl"
          style={{ background: `${accent}22`, color: accent, boxShadow: `0 0 30px ${accent}33` }}
        >
          {r.icon ?? "◆"}
        </span>
        <div>
          <h3 className="text-xl font-semibold">{r.title}</h3>
          {r.subtitle && <p className="text-sm text-white/50">{r.subtitle}</p>}
        </div>
      </div>

      {r.qr && <Qr value={r.value} color={accent} />}

      <p className="font-mono text-lg md:text-xl break-all tracking-wide text-white/90">{r.value}</p>

      {r.note && <p className="-mt-2 text-sm text-amber-300/80">⚠ {r.note}</p>}

      {r.link ? (
        <a
          href={r.link}
          target="_blank"
          rel="noreferrer"
          className="mt-auto inline-flex justify-center rounded-2xl py-3 font-medium transition-transform active:scale-95"
          style={{ background: accent }}
        >
          Перейти →
        </a>
      ) : (
        <button
          onClick={copy}
          className="mt-auto rounded-2xl py-3 font-medium border transition-all active:scale-95 cursor-pointer"
          style={{
            borderColor: `${accent}66`,
            background: copied ? accent : "transparent",
            color: copied ? "#05050a" : "white",
          }}
        >
          {copied ? "Скопировано ✓" : "Скопировать"}
        </button>
      )}
    </SpotlightCard>
  );
}

export default function App() {
  const root = useRef<HTMLDivElement>(null);
  useSmoothScroll();

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add("(prefers-reduced-motion: no-preference)", () => {
        // Hero
        gsap.from(".hero-sub, .hero-cta, .hero-scroll", {
          y: 30, autoAlpha: 0, duration: 1.1, ease: "power3.out", stagger: 0.12, delay: 0.9,
        });
        gsap.to(".hero-inner", {
          yPercent: 30, autoAlpha: 0.1, ease: "none",
          scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true },
        });
        gsap.to(".hero-scroll-dot", { y: 14, repeat: -1, yoyo: true, duration: 0.9, ease: "sine.inOut" });

        // Generic reveals
        gsap.utils.toArray<HTMLElement>(".reveal").forEach((el) =>
          gsap.from(el, {
            y: 70, autoAlpha: 0, duration: 1.1, ease: "power3.out",
            scrollTrigger: { trigger: el, start: "top 85%" },
          })
        );

        // About text: words light up on scroll
        gsap.fromTo(
          ".about-word",
          { opacity: 0.12 },
          {
            opacity: 1, stagger: 0.05, ease: "none",
            scrollTrigger: { trigger: ".about", start: "top 70%", end: "bottom 60%", scrub: true },
          }
        );

        // Uses: pinned horizontal scroll on desktop
        const track = document.querySelector<HTMLElement>(".uses-track");
        if (track && window.innerWidth >= 768) {
          gsap.to(track, {
            x: () => -(track.scrollWidth - window.innerWidth + 64),
            ease: "none",
            scrollTrigger: {
              trigger: ".uses", pin: true, scrub: 1, start: "top top",
              end: () => "+=" + (track.scrollWidth - window.innerWidth + 400),
              invalidateOnRefresh: true,
            },
          });
        }

        // Roadmap: line draws, items slide in
        gsap.fromTo(".road-line", { scaleY: 0 }, {
          scaleY: 1, ease: "none", transformOrigin: "top",
          scrollTrigger: { trigger: ".roadmap", start: "top 70%", end: "bottom 70%", scrub: true },
        });
        gsap.utils.toArray<HTMLElement>(".road-item").forEach((el) =>
          gsap.from(el, {
            x: -60, autoAlpha: 0, duration: 0.9, ease: "power3.out",
            scrollTrigger: { trigger: el, start: "top 80%" },
          })
        );

        // Perks pop
        gsap.from(".perk", {
          scale: 0.85, autoAlpha: 0, duration: 0.9, ease: "back.out(1.6)", stagger: 0.12,
          scrollTrigger: { trigger: ".perks", start: "top 75%" },
        });

        // Requisite cards
        gsap.from(".req-card", {
          y: 90, rotateX: -25, autoAlpha: 0, transformPerspective: 900, duration: 1.1,
          ease: "power4.out", stagger: 0.12,
          scrollTrigger: { trigger: ".req-grid", start: "top 80%" },
        });
      });

      // Goal counter + bar (works with reduced motion too, just instantly)
      if (site.goal.goal > 0) {
        const pct = Math.min(100, (site.goal.raised / site.goal.goal) * 100);
        const obj = { v: 0 };
        const counter = document.querySelector(".goal-count");
        gsap.to(obj, {
          v: site.goal.raised, duration: reduced() ? 0 : 2.2, ease: "power2.out",
          scrollTrigger: { trigger: ".goal", start: "top 75%", once: true },
          onUpdate: () => { if (counter) counter.textContent = fmt(obj.v); },
        });
        gsap.fromTo(".goal-bar", { width: "0%" }, {
          width: `${pct}%`, duration: reduced() ? 0 : 2.2, ease: "power2.out",
          scrollTrigger: { trigger: ".goal", start: "top 75%", once: true },
        });
      }
    },
    { scope: root }
  );

  const pct = site.goal.goal > 0 ? Math.min(100, Math.round((site.goal.raised / site.goal.goal) * 100)) : 0;

  return (
    <div ref={root} className="grain overflow-x-clip">
      {/* HERO */}
      <section className="hero relative h-svh min-h-[600px] flex items-center justify-center">
        <div className="absolute inset-0 -z-0">
          <Aurora colorStops={["#3b1fff", "#c026d3", "#22d3ee"]} amplitude={1.1} blend={0.6} speed={0.6} />
          <div className="absolute inset-0 bg-gradient-to-b from-transparent via-transparent to-[#05050a]" />
        </div>

        <div className="hero-inner relative z-10 px-6 text-center max-w-5xl">
          <p className="hero-sub mb-6 text-sm uppercase tracking-[0.35em] text-white/60">{site.name}</p>
          <SplitText
            text={site.title}
            tag="h1"
            className="text-5xl sm:text-7xl md:text-8xl font-bold tracking-tight leading-[0.95]"
            splitType="chars"
            effect="rise"
            mask
            delay={35}
            duration={1}
            trigger="load"
          />
          <p className="hero-sub mt-8 text-lg md:text-xl text-white/70 max-w-2xl mx-auto">{site.tagline}</p>
          <a
            href="#donate"
            className="hero-cta mt-10 inline-flex items-center gap-3 rounded-full bg-white px-8 py-4 text-lg font-semibold text-black transition-transform hover:scale-105 active:scale-95"
          >
            {site.ctaLabel} <span aria-hidden>↓</span>
          </a>
        </div>

        <div className="hero-scroll absolute bottom-8 left-1/2 -translate-x-1/2 z-10 h-10 w-6 rounded-full border border-white/30">
          <span className="hero-scroll-dot absolute left-1/2 top-2 size-1.5 -translate-x-1/2 rounded-full bg-white/80" />
        </div>
      </section>

      {/* ABOUT */}
      <section className="about px-6 py-32 md:py-48">
        <div className="mx-auto max-w-4xl">
          <p className="reveal mb-8 text-sm uppercase tracking-[0.3em] text-violet-300/80">{site.about.heading}</p>
          <p className="text-3xl md:text-5xl font-semibold leading-tight">
            {site.about.text.split(" ").map((w, i) => (
              <span key={i} className="about-word">{w} </span>
            ))}
          </p>
        </div>
      </section>

      {/* GOAL */}
      {site.goal.goal > 0 && (
        <section className="goal px-6 pb-32">
          <div className="reveal mx-auto max-w-4xl rounded-[2rem] border border-white/10 bg-white/[0.03] p-8 md:p-12 backdrop-blur">
            <p className="text-white/60">{site.goal.label}</p>
            <p className="mt-3 text-5xl md:text-7xl font-bold tabular-nums">
              <span className="goal-count">0</span>
              <span className="text-white/40"> / {fmt(site.goal.goal)} {site.goal.currency}</span>
            </p>
            <div className="mt-8 h-3 rounded-full bg-white/10 overflow-hidden">
              <div className="goal-bar h-full rounded-full bg-gradient-to-r from-violet-500 via-fuchsia-500 to-cyan-400" />
            </div>
            <p className="mt-3 text-right text-sm text-white/50">{pct}%</p>
          </div>
        </section>
      )}

      {/* USES */}
      {site.uses.length > 0 && (
        <section className="uses relative md:h-svh flex flex-col justify-center py-16 overflow-hidden">
          <h2 className="reveal px-6 md:px-16 mb-12 text-4xl md:text-6xl font-bold">{site.usesHeading}</h2>
          <div className="uses-track flex flex-col md:flex-row gap-6 px-6 md:px-16 md:w-max">
            {site.uses.map((u, i) => (
              <div
                key={i}
                className="reveal md:w-[420px] shrink-0 rounded-[2rem] border border-white/10 bg-gradient-to-br from-white/[0.07] to-white/[0.01] p-10"
              >
                <span className="text-7xl font-bold text-white/10">{String(i + 1).padStart(2, "0")}</span>
                <h3 className="mt-6 text-2xl font-semibold">{u.title}</h3>
                <p className="mt-3 text-white/60">{u.text}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* ROADMAP */}
      {site.roadmap.length > 0 && (
        <section className="roadmap px-6 py-32">
          <div className="mx-auto max-w-3xl">
            <h2 className="reveal mb-16 text-4xl md:text-6xl font-bold">{site.roadmapHeading}</h2>
            <div className="relative pl-10">
              <div className="absolute left-[7px] top-2 bottom-2 w-px bg-white/10" />
              <div className="road-line absolute left-[7px] top-2 bottom-2 w-px bg-gradient-to-b from-violet-500 via-fuchsia-500 to-cyan-400" />
              {site.roadmap.map((r, i) => (
                <div key={i} className="road-item relative pb-14 last:pb-0">
                  <span
                    className={`absolute -left-10 top-1.5 size-[15px] rounded-full border-2 ${
                      r.status === "now"
                        ? "border-fuchsia-400 bg-fuchsia-500 shadow-[0_0_20px_#d946ef]"
                        : r.status === "done"
                        ? "border-cyan-400 bg-cyan-400"
                        : "border-white/30 bg-[#05050a]"
                    }`}
                  />
                  <p className="text-sm uppercase tracking-[0.25em] text-white/50">
                    {r.stage}
                    {r.status === "now" && <span className="ml-3 rounded-full bg-fuchsia-500/20 px-2 py-0.5 text-fuchsia-300 normal-case tracking-normal">сейчас</span>}
                  </p>
                  <h3 className="mt-2 text-2xl md:text-3xl font-semibold">{r.title}</h3>
                  <p className="mt-2 text-white/60 max-w-xl">{r.text}</p>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* PERKS */}
      {site.perks.length > 0 && (
        <section className="perks px-6 pb-16">
          <div className="mx-auto max-w-6xl">
            <h2 className="reveal mb-12 text-center text-4xl md:text-6xl font-bold">{site.perksHeading}</h2>
            <div className="grid gap-6 md:grid-cols-3">
              {site.perks.map((p, i) => (
                <div key={i} className="perk rounded-[2rem] border border-white/10 bg-white/[0.03] p-8 text-center">
                  <h3 className="text-xl font-semibold">{p.title}</h3>
                  <p className="mt-3 text-white/60">{p.text}</p>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* DONATE */}
      <section id="donate" className="px-6 py-32">
        <div className="mx-auto max-w-6xl">
          <h2 className="reveal text-center text-4xl md:text-6xl font-bold">
            <ShinyText text="Реквизиты" color="#cfcfe0" shineColor="#ffffff" speed={3} />
          </h2>
          <p className="reveal mt-4 text-center text-white/60">Нажмите «Скопировать» и вставьте в приложении банка или кошелька</p>
          <div className="reveal mx-auto mt-10 max-w-2xl rounded-[2rem] border border-fuchsia-400/20 bg-fuchsia-500/[0.06] p-6 text-center">
            <p className="text-lg font-semibold">{site.support.heading} ❤</p>
            <p className="mt-2 text-white/60">{site.support.text}</p>
          </div>
          <div className="req-grid mt-16 flex flex-wrap justify-center gap-6">
            {site.requisites.map((r, i) => (
              <RequisiteCard key={i} r={r} />
            ))}
          </div>
        </div>
      </section>

      {/* FOOTER */}
      <footer className="px-6 pt-16 pb-12 text-center">
        <p className="reveal text-3xl md:text-5xl font-bold">{site.thanks}</p>
        {site.socials.length > 0 && (
          <div className="mt-8 flex justify-center gap-6 text-white/60">
            {site.socials.map((s) => (
              <a key={s.url} href={s.url} target="_blank" rel="noreferrer" className="hover:text-white">
                {s.label}
              </a>
            ))}
          </div>
        )}
        <p className="mt-12 text-xs text-white/30">© {new Date().getFullYear()} {site.name}</p>
      </footer>
    </div>
  );
}
