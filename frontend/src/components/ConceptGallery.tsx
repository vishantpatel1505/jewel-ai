import type { ImageVariant } from "../types";

interface Props {
  images: ImageVariant[];
  selectedId: string | null;
  onSelect: (img: ImageVariant) => void;
  isLoading?: boolean;
}

export function ConceptGallery({ images, selectedId, onSelect, isLoading }: Props) {
  const variants = images.filter((i) => i.type === "photoreal");
  const angles   = images.filter((i) => i.type === "angle_view");

  if (isLoading) {
    return (
      <div>
        <div className="label mb-4">Generating Concepts</div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: ".75rem" }}>
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="shimmer" style={{ aspectRatio: "1", borderRadius: "1rem" }} />
          ))}
        </div>
      </div>
    );
  }

  if (!variants.length) return null;

  return (
    <div className="anim-up">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <div className="label">Concept Gallery</div>
          <p className="mt-1" style={{ fontSize: ".78rem", color: "var(--text-2)", fontFamily: "sans-serif" }}>
            {variants.length} unique interpretations — select your favourite
          </p>
        </div>
        {selectedId && (
          <div
            className="flex items-center gap-2 px-3 py-1.5 rounded-full"
            style={{ background: "rgba(201,168,76,.09)", border: "1px solid rgba(201,168,76,.2)" }}
          >
            <div className="w-1.5 h-1.5 rounded-full" style={{ background: "var(--gold)" }} />
            <span style={{ fontSize: ".62rem", color: "var(--gold)", fontFamily: "sans-serif", letterSpacing: ".1em", textTransform: "uppercase" }}>
              Selected
            </span>
          </div>
        )}
      </div>

      {/* 5-up grid */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: ".75rem" }}>
        {variants.map((img, i) => (
          <div
            key={img.id}
            className={`concept-card anim-up-${Math.min(i + 1, 5)} ${selectedId === img.id ? "selected" : ""}`}
            onClick={() => onSelect(img)}
          >
            <img
              src={img.url}
              alt={img.title}
              style={{ width: "100%", height: "100%", objectFit: "cover", display: "block" }}
            />
            <div className="concept-label">{img.title}</div>
            {selectedId === img.id && (
              <div
                className="absolute top-2 right-2 w-5 h-5 rounded-full flex items-center justify-center"
                style={{ background: "var(--gold)", zIndex: 2 }}
              >
                <svg width="10" height="8" viewBox="0 0 10 8" fill="none">
                  <path d="M1 4l2.8 2.8L9 1" stroke="#080810" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Angle views */}
      {angles.length > 0 && (
        <div className="mt-5">
          <div className="label mb-3">Viewing Angles</div>
          <div className="angle-strip">
            {angles.map((img) => (
              <div
                key={img.id}
                className={`angle-thumb ${selectedId === img.id ? "active" : ""}`}
                onClick={() => onSelect(img)}
                title={img.title}
              >
                <img src={img.url} alt={img.title} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
