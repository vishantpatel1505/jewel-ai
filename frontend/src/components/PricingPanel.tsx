import { useEffect, useState } from "react";
import type { DesignSpec, PriceBreakdown } from "../types";
import { estimatePrice } from "../api";

function AnimCount({ value }: { value: number }) {
  const [n, setN] = useState(0);
  useEffect(() => {
    if (!value) { setN(0); return; }
    const steps = 36, dur = 700;
    const inc = value / steps;
    let cur = 0;
    const t = setInterval(() => {
      cur += inc;
      if (cur >= value) { setN(value); clearInterval(t); }
      else setN(cur);
    }, dur / steps);
    return () => clearInterval(t);
  }, [value]);
  return <>${n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</>;
}

function Row({ label, value, raw, bold, muted }: { label: string; value: string; raw?: number; bold?: boolean; muted?: boolean }) {
  return (
    <div className="price-row" style={bold ? { borderTop: "1px solid rgba(201,168,76,.18)", paddingTop: ".875rem", marginTop: ".25rem" } : {}}>
      <span style={{ color: muted ? "var(--text-3)" : "var(--text-2)", fontFamily: "sans-serif", fontSize: ".82rem" }}>{label}</span>
      <span style={{ color: bold ? "var(--gold-light)" : muted ? "var(--text-3)" : "var(--text-1)", fontWeight: bold ? 600 : 400, fontSize: bold ? "1.05rem" : ".85rem", fontFamily: bold ? "Georgia,serif" : "sans-serif" }}>
        {raw !== undefined ? <AnimCount value={raw} /> : value}
      </span>
    </div>
  );
}

interface Props {
  designSpec: DesignSpec | null;
  price: PriceBreakdown | null;
  onPrice: (p: PriceBreakdown) => void;
}

export function PricingPanel({ designSpec, price, onPrice }: Props) {
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  async function calc() {
    if (!designSpec) return;
    setLoading(true); setErr(null);
    try {
      const res = await estimatePrice(designSpec);
      onPrice(res);
    } catch { setErr("Unable to calculate. Please try again."); }
    finally { setLoading(false); }
  }

  const raw = (price as any)?._raw;

  return (
    <div>
      <div className="flex items-center justify-between mb-5">
        <div>
          <div className="label">Pricing Estimate</div>
          <p className="mt-1" style={{ fontSize: ".72rem", color: "var(--text-3)", fontFamily: "sans-serif" }}>Real-time material calculation</p>
        </div>
        <button onClick={calc} disabled={!designSpec || loading} className="btn-ghost"
          style={{ fontSize: ".62rem", padding: ".45rem .9rem", opacity: !designSpec || loading ? .45 : 1 }}>
          {loading
            ? <span className="flex items-center gap-2"><svg className="spin" width="11" height="11" viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" strokeDasharray="31.4" strokeDashoffset="10" /></svg>Calculating</span>
            : "Calculate"}
        </button>
      </div>

      {err && <p style={{ fontSize: ".75rem", color: "#ef4444", fontFamily: "sans-serif", marginBottom: "1rem" }}>{err}</p>}

      {!price && !loading && (
        <div className="rounded-xl p-6 text-center" style={{ background: "rgba(201,168,76,.03)", border: "1px dashed rgba(201,168,76,.14)" }}>
          <div style={{ fontSize: "2rem", marginBottom: ".5rem" }}>💎</div>
          <p style={{ fontSize: ".8rem", color: "var(--text-3)", fontFamily: "sans-serif" }}>Generate a design first, then calculate your price estimate</p>
        </div>
      )}

      {loading && (
        <div className="space-y-3">
          {["Metal & Gold", "Gemstone", "Making Charges", "Tax & Delivery"].map(l => (
            <div key={l} className="price-row">
              <span style={{ color: "var(--text-3)", fontFamily: "sans-serif", fontSize: ".82rem" }}>{l}</span>
              <div className="shimmer rounded" style={{ width: 80, height: 14 }} />
            </div>
          ))}
        </div>
      )}

      {price && !loading && (
        <div className="anim-up">
          <Row label="Metal & Gold"    value={price.gold_price}    raw={raw?.gold_price} />
          <Row label="Gemstone"        value={price.diamond_price} raw={raw?.diamond_price} />
          <Row label="Making Charges"  value={price.making_charge} raw={raw?.making_charge} />
          {raw?.customization_fee > 0 && <Row label="Customization" value={(price as any).customization_fee} raw={raw.customization_fee} muted />}
          {raw?.certification > 0     && <Row label="Certification (GIA)" value={(price as any).certification} raw={raw.certification} muted />}
          <Row label="Tax (8%)"        value={price.tax}           raw={raw?.tax}      muted />
          <Row label="Delivery"        value={price.delivery}      raw={raw?.delivery} muted />
          <Row label="Total Estimate"  value={price.total}         raw={raw?.total}    bold />
          <p className="mt-3" style={{ fontSize: ".62rem", color: "var(--text-3)", fontFamily: "sans-serif", lineHeight: 1.5 }}>
            * Estimate based on current market rates. Final price confirmed at order.
          </p>
        </div>
      )}
    </div>
  );
}
