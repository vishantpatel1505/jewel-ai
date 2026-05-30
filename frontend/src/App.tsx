import { useEffect, useRef, useState } from "react";
import { Preview3D }           from "./components/Preview3D";
import { ConceptGallery }      from "./components/ConceptGallery";
import { ChatAssistant }       from "./components/ChatAssistant";
import { PricingPanel }        from "./components/PricingPanel";
import { CustomizationStudio } from "./components/CustomizationStudio";
import { generateDesign, saveDesign, downloadPdf, placeOrder } from "./api";
import type { DesignSpec, ImageVariant, PriceBreakdown } from "./types";

// ── Constants ─────────────────────────────────────────────────────────────────
const TYPES = ["ring", "necklace", "bracelet", "earrings", "pendant"];

const EXAMPLES = [
  "Luxury vintage diamond engagement ring with halo setting and rose gold band",
  "Royal Indian bridal necklace with emerald drops and 22k gold filigree",
  "Minimal platinum solitaire with oval cut diamond",
  "Art Deco sapphire bracelet with white gold milgrain detail",
  "Bold statement ruby earrings with pavé diamond surround",
];

// ── Loading overlay ───────────────────────────────────────────────────────────
function LoadingOverlay({ msg }: { msg: string }) {
  return (
    <div className="fixed inset-0 z-50 flex flex-col items-center justify-center"
      style={{ background: "rgba(8,8,16,.93)", backdropFilter: "blur(14px)" }}>
      <div className="relative mb-8" style={{ width: 80, height: 80 }}>
        <div className="absolute inset-0 rounded-full" style={{ border: "1.5px solid rgba(201,168,76,.14)" }} />
        <div className="absolute inset-0 rounded-full spin"
          style={{ border: "1.5px solid transparent", borderTopColor: "var(--gold)", borderRightColor: "rgba(201,168,76,.3)" }} />
        <div className="absolute inset-0 flex items-center justify-center" style={{ fontSize: "1.6rem" }}>💎</div>
      </div>
      <p className="gold-text" style={{ fontFamily: "Georgia,serif", fontSize: "1.2rem", letterSpacing: ".05em", marginBottom: ".5rem" }}>
        Creating Your Vision
      </p>
      <p style={{ fontSize: ".78rem", color: "var(--text-3)", fontFamily: "sans-serif", letterSpacing: ".08em" }}>{msg}</p>
      <div className="flex gap-2 mt-6">
        {[0,1,2,3,4].map(i => (
          <div key={i} className="w-1.5 h-1.5 rounded-full"
            style={{ background: "var(--gold)", animation: `bounce 1.5s ease-in-out ${i*.2}s infinite`, opacity: .3 }} />
        ))}
      </div>
    </div>
  );
}

// ── Spec badge ────────────────────────────────────────────────────────────────
function Badge({ label, value }: { label: string; value?: string }) {
  if (!value || value === "N/A" || value === "undefined" || value === "null") return null;
  return (
    <div className="flex flex-col gap-0.5 px-3 py-2 rounded-xl"
      style={{ background: "rgba(201,168,76,.05)", border: "1px solid rgba(201,168,76,.1)" }}>
      <span style={{ fontSize: ".52rem", color: "var(--gold)", fontFamily: "sans-serif", letterSpacing: ".14em", textTransform: "uppercase" }}>{label}</span>
      <span style={{ fontSize: ".8rem", color: "var(--text-1)", fontFamily: "Georgia,serif" }}>{value}</span>
    </div>
  );
}

// ── Tab type ──────────────────────────────────────────────────────────────────
type Tab = "gallery" | "3d" | "customize" | "pricing";

// ── App ───────────────────────────────────────────────────────────────────────
export default function App() {
  const [prompt,       setPrompt]       = useState("");
  const [type,         setType]         = useState("ring");
  const [spec,         setSpec]         = useState<DesignSpec | null>(null);
  const [images,       setImages]       = useState<ImageVariant[]>([]);
  const [selected,     setSelected]     = useState<ImageVariant | null>(null);
  const [price,        setPrice]        = useState<PriceBreakdown | null>(null);
  const [history,      setHistory]      = useState<Array<{ spec: DesignSpec; images: ImageVariant[]; price: PriceBreakdown | null }>>([]);
  const [specDirty,    setSpecDirty]    = useState(false);
  const [generating,   setGenerating]   = useState(false);
  const [tab,          setTab]          = useState<Tab>("gallery");
  const [status,       setStatus]       = useState<string | null>(null);
  const studioRef = useRef<HTMLDivElement>(null);

  // Scroll to studio after generation
  useEffect(() => {
    if (images.length > 0) {
      setTimeout(() => studioRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }), 350);
    }
  }, [images]);

  async function generate() {
    if (!prompt.trim()) return;
    setGenerating(true);
    setImages([]); setSelected(null); setPrice(null); setStatus(null);
    try {
      const res = await generateDesign(prompt, type, { style: "Luxury", metal: "18k rose gold", stone: "diamond", carat: 1.0, band_style: "prong" });
      if (spec && images.length) {
        setHistory(h => [{ spec, images, price }, ...h].slice(0, 12));
      }
      setSpec(res.design_spec);
      setImages(res.images);
      setSelected(res.images[0] ?? null);
      if (res.price) {
        setPrice(res.price);
        setStatus("Concepts ready — price estimate loaded.");
      } else if (res.metadata?.price_breakdown) {
        setPrice(res.metadata.price_breakdown);
        setStatus("Concepts ready — price estimate loaded.");
      } else {
        setStatus("5 concepts ready — select your favourite to continue.");
      }
      setTab("gallery");
    } catch {
      setStatus("Unable to generate — check the backend connection.");
    } finally {
      setGenerating(false);
    }
  }

  function handleSelectImage(img: ImageVariant) {
    setSelected(img);
    if (spec) {
      // store selected variant id and last selected prompt into spec for 3D preview or save
      setSpec({ ...spec, free_text: img.title });
    }
  }

  function updateSpec(u: Partial<DesignSpec>) {
    if (!spec) return;
    setSpec({ ...spec, ...u });
    setSpecDirty(true);
    setPrice(null);
  }

  async function regenerateFromSpec() {
    if (!spec) return;
    // Use the prompt-free regeneration: call backend with current spec fields
    setGenerating(true);
    setStatus("Regenerating concepts based on your customizations...");
    try {
      const res = await generateDesign(prompt || "", spec.jewelry_type || "ring", { ...spec });
      if (spec && images.length) setHistory(h => [{ spec, images, price }, ...h].slice(0, 12));
      setSpec(res.design_spec);
      setImages(res.images);
      setSelected(res.images[0] ?? null);
      if (res.price) setPrice(res.price);
      setSpecDirty(false);
      setStatus("Updated concepts — select a concept to continue.");
      setTab("gallery");
    } catch (err) {
      setStatus("Unable to regenerate designs.");
    } finally {
      setGenerating(false);
    }
  }

  async function save() {
    if (!spec || !images.length || !price) { setStatus("Generate a design and calculate pricing first."); return; }
    try {
      await saveDesign(`${spec.style} ${spec.jewelry_type}`, prompt, spec, images, price);
      setStatus("Design saved to your collection.");
    } catch { setStatus("Unable to save design."); }
  }

  async function exportPdf() {
    if (!spec || !images.length || !price) { setStatus("Generate a design and calculate pricing first."); return; }
    try {
      const res = await downloadPdf(`JewelAI — ${spec.style} ${spec.jewelry_type}`, prompt, spec, images, price);
      const bin = atob(res.pdfBase64);
      const buf = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
      const url = URL.createObjectURL(new Blob([buf], { type: "application/pdf" }));
      const a = document.createElement("a"); a.href = url; a.download = "jewelai-brief.pdf"; a.click();
      URL.revokeObjectURL(url);
      setStatus("PDF downloaded.");
    } catch { setStatus("PDF export failed."); }
  }

  async function order() {
    if (!spec || !images.length || !price) { setStatus("Complete design and pricing before ordering."); return; }
    try {
      await placeOrder(price, spec, images, `Order — ${spec.jewelry_type}`, prompt);
      setStatus("Order received. Our luxury concierge will contact you shortly.");
    } catch { setStatus("Unable to place order at this time."); }
  }

  const hasDesign = images.length > 0 && spec;

  return (
    <div style={{ background: "var(--obsidian)", minHeight: "100vh" }}>
      {generating && <LoadingOverlay msg="Fetching 8 AI images server-side — takes ~30s, images appear instantly after…" />}

      {/* ── Nav ──────────────────────────────────────────────────────────── */}
      <nav style={{ position: "sticky", top: 0, zIndex: 40, height: 58,
        background: "rgba(8,8,16,.88)", backdropFilter: "blur(20px)",
        borderBottom: "1px solid var(--border)",
        display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 1.5rem" }}>
        <div className="flex items-center gap-3">
          <div className="w-7 h-7 rounded-full flex items-center justify-center"
            style={{ background: "linear-gradient(135deg,#c9a84c,#9a7030)" }}>
            <span style={{ fontSize: ".75rem" }}>💎</span>
          </div>
          <span className="gold-text" style={{ fontFamily: "Georgia,serif", fontSize: "1.05rem", letterSpacing: ".05em" }}>JewelAI</span>
          <span style={{ fontSize: ".58rem", color: "var(--text-3)", fontFamily: "sans-serif", letterSpacing: ".16em",
            textTransform: "uppercase", paddingLeft: ".5rem", borderLeft: "1px solid var(--border)" }}>Studio</span>
        </div>
        {status && (
          <p style={{ fontSize: ".68rem", color: "var(--text-2)", fontFamily: "sans-serif", maxWidth: 340, textAlign: "right" }}>{status}</p>
        )}
      </nav>

      {/* ── Hero ─────────────────────────────────────────────────────────── */}
      <section className="hero-bg relative overflow-hidden" style={{ padding: "5rem 0 4rem" }}>
        <div className="orb orb-gold" style={{ width: 600, height: 600, top: -200, left: -80, opacity: .12 }} />
        <div className="orb orb-purple" style={{ width: 400, height: 400, bottom: -100, right: "8%", opacity: .1 }} />

        <div className="relative" style={{ maxWidth: 860, margin: "0 auto", padding: "0 1.5rem", textAlign: "center" }}>
          {/* Eyebrow */}
          <div className="anim-up flex items-center justify-center gap-3 mb-6">
            <div className="divider" style={{ width: 40 }} />
            <span className="label">JewelAI Studio</span>
            <div className="divider" style={{ width: 40 }} />
          </div>

          {/* Headline */}
          <h1 className="anim-up-1 gold-text"
            style={{ fontFamily: "Georgia,serif", fontSize: "clamp(2.4rem,6vw,4.4rem)", fontWeight: 400, lineHeight: 1.14, letterSpacing: "-.01em", marginBottom: "1.2rem" }}>
            Imagine Your<br />Dream Jewelry
          </h1>

          <p className="anim-up-2"
            style={{ fontFamily: "Georgia,serif", fontSize: "1.1rem", color: "var(--text-2)", lineHeight: 1.75, maxWidth: 520, margin: "0 auto 2.5rem" }}>
            Describe your vision in natural language. Our AI luxury consultant crafts five unique interpretations, just for you.
          </p>

          {/* Prompt card */}
          <div className="anim-up-3 glass" style={{ padding: "1.5rem", marginBottom: "1.5rem", textAlign: "left" }}>
            <textarea value={prompt} onChange={e => setPrompt(e.target.value)}
              rows={3} placeholder='Describe your dream jewelry... e.g. "A delicate rose gold ring with a pear-shaped diamond and vintage milgrain detail"'
              className="input-hero" style={{ marginBottom: "1rem" }} />

            <div className="flex items-center gap-3 flex-wrap">
              {/* Type pills */}
              <div className="flex gap-2 flex-wrap flex-1">
                {TYPES.map(t => (
                  <button key={t} onClick={() => setType(t)} className="btn-ghost"
                    style={{ padding: ".38rem .9rem", fontSize: ".62rem", textTransform: "capitalize",
                      background: type === t ? "rgba(201,168,76,.12)" : "transparent",
                      borderColor: type === t ? "var(--gold)" : "var(--border)",
                      color: type === t ? "var(--gold)" : "var(--text-2)" }}>
                    {t}
                  </button>
                ))}
              </div>
              {/* CTA */}
              <button onClick={generate} disabled={generating || !prompt.trim()}
                className="btn-gold pulse-glow" style={{ opacity: generating || !prompt.trim() ? .55 : 1 }}>
                {generating ? "Generating…" : "✦ Create Concepts"}
              </button>
            </div>
          </div>

          {/* Examples */}
          <div className="anim-up-4">
            <p style={{ fontSize: ".62rem", color: "var(--text-3)", fontFamily: "sans-serif", letterSpacing: ".12em", textTransform: "uppercase", marginBottom: ".75rem" }}>
              Try an example
            </p>
            <div className="flex flex-wrap gap-2 justify-center">
              {EXAMPLES.map(ex => (
                <button key={ex} onClick={() => setPrompt(ex)} className="btn-ghost"
                  style={{ fontSize: ".68rem", padding: ".38rem .875rem", maxWidth: 280, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                  {ex}
                </button>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* ── AI Studio ────────────────────────────────────────────────────── */}
      {hasDesign && (
        <div ref={studioRef} style={{ padding: "4rem 0" }}>
          <div style={{ maxWidth: 1280, margin: "0 auto", padding: "0 1.5rem" }}>

            {/* Studio header */}
            <div className="flex items-end justify-between mb-7 anim-up flex-wrap gap-4">
              <div>
                <div className="label mb-2">AI Studio</div>
                <h2 className="gold-text" style={{ fontFamily: "Georgia,serif", fontSize: "2rem", fontWeight: 400 }}>
                  {spec.style} {spec.jewelry_type.charAt(0).toUpperCase() + spec.jewelry_type.slice(1)}
                </h2>
              </div>
              <div className="flex gap-2 flex-wrap">
                <button onClick={save}      disabled={!price} className="btn-ghost" style={{ opacity: !price ? .45 : 1 }}>Save Design</button>
                <button onClick={exportPdf} disabled={!price} className="btn-ghost" style={{ opacity: !price ? .45 : 1 }}>Export PDF</button>
                <button onClick={order}     disabled={!price} className="btn-gold"  style={{ opacity: !price ? .45 : 1 }}>✦ Place Order</button>
              </div>
            </div>

            {/* Spec badges */}
            <div className="flex gap-2 flex-wrap mb-7 anim-up-1">
              <Badge label="Metal"   value={spec.metal} />
              <Badge label="Stone"   value={spec.stone} />
              <Badge label="Style"   value={spec.style} />
              <Badge label="Setting" value={spec.band_style} />
              <Badge label="Carat"   value={spec.carat ? `${spec.carat}ct` : undefined} />
              <Badge label="Size"    value={spec.ring_size} />
            </div>

            {/* Two-column layout */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 380px", gap: "1.5rem" }}>

              {/* Left: tabs */}
              <div className="space-y-5">
                {/* Tab nav */}
                <div className="tabs anim-up-2" style={{ width: "fit-content" }}>
                  {([
                    { id: "gallery",   label: "Concepts"  },
                    { id: "3d",        label: "3D Preview" },
                    { id: "customize", label: "Customize"  },
                    { id: "pricing",   label: "Pricing"    },
                  ] as { id: Tab; label: string }[]).map(t => (
                    <button key={t.id} className={`tab ${tab === t.id ? "active" : ""}`} onClick={() => setTab(t.id)}>
                      {t.label}
                    </button>
                  ))}
                </div>

                {/* Panel */}
                <div className="glass anim-up-3" style={{ padding: "1.75rem" }}>
                  {tab === "gallery" && (
                    <ConceptGallery images={images} selectedId={selected?.id ?? null} onSelect={handleSelectImage} isLoading={generating} />
                  )}

                  {tab === "3d" && (
                    <div>
                      <div className="label mb-4">3D Jewelry Preview</div>
                      <Preview3D designSpec={spec} selectedImage={selected} />
                      
                      <p className="mt-3" style={{ fontSize: ".72rem", color: "var(--text-3)", fontFamily: "sans-serif" }}>
                        Drag to rotate · Simulated 3D model based on your design spec
                      </p>
                      {selected && (
                        <div className="mt-6">
                          <div className="label mb-3">Selected Concept</div>
                          <div className="rounded-2xl overflow-hidden" style={{ border: "1px solid var(--border)", maxHeight: 400 }}>
                            <img src={selected.url} alt={selected.title} style={{ width: "100%", objectFit: "cover" }} />
                          </div>
                          <p className="mt-2" style={{ fontSize: ".68rem", color: "var(--gold)", fontFamily: "sans-serif", letterSpacing: ".08em" }}>
                            {selected.title}
                          </p>
                        </div>
                      )}
                    </div>
                  )}

                  {tab === "customize" && (
                    <CustomizationStudio spec={spec} onChange={updateSpec} onUpdate={regenerateFromSpec} />
                  )}

                  {tab === "pricing" && (
                    <PricingPanel designSpec={spec} price={price} onPrice={setPrice} />
                  )}
                </div>
              </div>

              {/* Right: chat + price summary */}
              <div className="space-y-4">
                <div className="glass anim-up-3" style={{ padding: "1.75rem" }}>
                  <ChatAssistant designSpec={spec} />
                </div>

                {price && (
                  <div className="glass anim-scale" style={{ padding: "1.25rem" }}>
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="label mb-1">Total Estimate</div>
                        <div className="gold-text" style={{ fontFamily: "Georgia,serif", fontSize: "1.7rem", fontWeight: 400 }}>
                          {price.total}
                        </div>
                      </div>
                      <button onClick={order} className="btn-gold" style={{ fontSize: ".68rem", padding: ".7rem 1.2rem" }}>
                        Order Now
                      </button>
                    </div>
                  </div>
                )}

                {/* Prompt echo */}
                <div className="rounded-2xl p-4" style={{ background: "rgba(201,168,76,.04)", border: "1px solid rgba(201,168,76,.08)" }}>
                  <div className="label mb-2" style={{ fontSize: ".52rem" }}>Your Vision</div>
                  <p style={{ fontSize: ".8rem", color: "var(--text-2)", fontFamily: "Georgia,serif", lineHeight: 1.65, fontStyle: "italic" }}>
                    "{prompt}"
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ── Empty state ───────────────────────────────────────────────────── */}
      {!hasDesign && !generating && (
        <div style={{ padding: "3rem 0 5rem" }}>
          <div style={{ maxWidth: 1280, margin: "0 auto", padding: "0 1.5rem" }}>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 380px", gap: "1.5rem" }}>
              <div className="glass flex flex-col items-center justify-center text-center" style={{ minHeight: 380, padding: "3rem" }}>
                <div style={{ fontSize: "2.5rem", marginBottom: "1.5rem", opacity: .35 }}>✦</div>
                <h3 style={{ fontFamily: "Georgia,serif", fontSize: "1.4rem", color: "var(--text-2)", marginBottom: ".75rem" }}>
                  Your concepts will appear here
                </h3>
                <p style={{ fontSize: ".85rem", color: "var(--text-3)", fontFamily: "sans-serif", maxWidth: 300, lineHeight: 1.65 }}>
                  Describe your dream jewelry above and click "Create Concepts" to generate 5 unique AI interpretations
                </p>
              </div>
              <div className="glass" style={{ padding: "1.75rem" }}>
                <ChatAssistant designSpec={null} />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ── Footer ───────────────────────────────────────────────────────── */}
      <footer style={{ borderTop: "1px solid var(--border)", padding: "2rem 1.5rem", textAlign: "center" }}>
        <p style={{ fontSize: ".6rem", color: "var(--text-3)", fontFamily: "sans-serif", letterSpacing: ".16em", textTransform: "uppercase" }}>
          JewelAI Studio · Luxury AI Jewelry Creation · All designs are AI-generated concepts
        </p>
      </footer>
    </div>
  );
}
