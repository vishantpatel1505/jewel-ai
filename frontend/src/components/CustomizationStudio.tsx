import type { DesignSpec } from "../types";

const METALS = [
  { v: "18k yellow gold", l: "Yellow Gold", c: "#d4af37" },
  { v: "18k rose gold",   l: "Rose Gold",   c: "#e8b4a0" },
  { v: "18k white gold",  l: "White Gold",  c: "#dce8f0" },
  { v: "platinum",        l: "Platinum",    c: "#e8eef2" },
  { v: "sterling silver", l: "Silver",      c: "#c8d4dc" },
];
const STONES = [
  { v: "diamond",    l: "Diamond",    c: "#e8f0ff" },
  { v: "ruby",       l: "Ruby",       c: "#cc1a3a" },
  { v: "emerald",    l: "Emerald",    c: "#0d7a5f" },
  { v: "sapphire",   l: "Sapphire",   c: "#1a3acc" },
  { v: "moissanite", l: "Moissanite", c: "#c8e8f8" },
];
const STYLES   = ["Luxury", "Classic", "Modern", "Vintage", "Art Deco", "Minimal", "Bold"];
const SETTINGS = ["Prong", "Halo", "Bezel", "Pavé", "Solitaire", "Three-Stone"];
const CARATS   = [0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0];

function Swatch({ color, label, active, onClick }: { color: string; label: string; active: boolean; onClick: () => void }) {
  return (
    <div className="flex flex-col items-center gap-1.5">
      <button onClick={onClick} title={label}
        className={`swatch ${active ? "active" : ""}`}
        style={{ background: color }} />
      <span style={{ fontSize: ".52rem", color: "var(--text-3)", fontFamily: "sans-serif", textAlign: "center", maxWidth: 38, lineHeight: 1.2 }}>
        {label}
      </span>
    </div>
  );
}

function PillBtn({ label, active, onClick }: { label: string; active: boolean; onClick: () => void }) {
  return (
    <button onClick={onClick} className="btn-ghost"
      style={{ padding: ".32rem .8rem", fontSize: ".62rem",
        background: active ? "rgba(201,168,76,.13)" : "transparent",
        borderColor: active ? "var(--gold)" : "var(--border)",
        color: active ? "var(--gold)" : "var(--text-2)" }}>
      {label}
    </button>
  );
}

function FieldLabel({ children }: { children: React.ReactNode }) {
  return (
    <div className="label mb-2.5" style={{ fontSize: ".62rem" }}>{children}</div>
  );
}

export function CustomizationStudio({ spec, onChange, onUpdate }: { spec: DesignSpec; onChange: (u: Partial<DesignSpec>) => void; onUpdate?: () => void }) {
  return (
    <div className="space-y-6">
      <div>
        <div className="label">Customization Studio</div>
        <p className="mt-1" style={{ fontSize: ".72rem", color: "var(--text-3)", fontFamily: "sans-serif" }}>Refine every detail of your design</p>
      </div>

      {/* Metal */}
      <div>
        <FieldLabel>Metal</FieldLabel>
        <div className="flex gap-3 flex-wrap">
          {METALS.map(m => <Swatch key={m.v} color={m.c} label={m.l} active={spec.metal === m.v} onClick={() => onChange({ metal: m.v })} />)}
        </div>
      </div>

      {/* Stone */}
      <div>
        <FieldLabel>Center Stone</FieldLabel>
        <div className="flex gap-3 flex-wrap">
          {STONES.map(s => <Swatch key={s.v} color={s.c} label={s.l} active={spec.stone === s.v} onClick={() => onChange({ stone: s.v })} />)}
        </div>
      </div>

      {/* Carat */}
      <div>
        <FieldLabel>Carat Weight — <span style={{ color: "var(--gold)" }}>{spec.carat || 1.0}ct</span></FieldLabel>
        <div className="flex gap-2 flex-wrap">
          {CARATS.map(c => <PillBtn key={c} label={`${c}ct`} active={spec.carat === c} onClick={() => onChange({ carat: c })} />)}
        </div>
      </div>

      {/* Style */}
      <div>
        <FieldLabel>Style</FieldLabel>
        <div className="flex gap-2 flex-wrap">
          {STYLES.map(s => <PillBtn key={s} label={s} active={spec.style?.toLowerCase() === s.toLowerCase()} onClick={() => onChange({ style: s })} />)}
        </div>
      </div>

      {/* Setting */}
      <div>
        <FieldLabel>Setting</FieldLabel>
        <div className="flex gap-2 flex-wrap">
          {SETTINGS.map(s => <PillBtn key={s} label={s} active={spec.band_style?.toLowerCase() === s.toLowerCase()} onClick={() => onChange({ band_style: s.toLowerCase() })} />)}
        </div>
      </div>

      {/* Ring size + Engraving */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <FieldLabel>Ring Size (US)</FieldLabel>
          <input type="text" value={spec.ring_size || ""} onChange={e => onChange({ ring_size: e.target.value })}
            placeholder="e.g. 6.5" className="input" style={{ fontSize: ".875rem" }} />
        </div>
        <div>
          <FieldLabel>Engraving</FieldLabel>
          <input type="text" value={spec.engraving || ""} onChange={e => onChange({ engraving: e.target.value })}
            placeholder="e.g. Forever & Always" className="input" style={{ fontSize: ".875rem" }} />
        </div>
      </div>
      <div className="mt-4">
        <button onClick={() => onUpdate?.()} className="btn-gold" style={{ padding: ".6rem 1rem" }}>
          Update Design
        </button>
      </div>
    </div>
  );
}
