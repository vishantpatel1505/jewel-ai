import { useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls, Environment } from "@react-three/drei";
import * as THREE from "three";
import type { DesignSpec, ImageVariant } from "../types";

function metalProps(metal: string) {
  const m = (metal || "").toLowerCase();
  if (m.includes("rose"))     return { color: "#e8b4a0", roughness: 0.08, metalness: 0.95 };
  if (m.includes("white"))    return { color: "#dce8f0", roughness: 0.06, metalness: 0.98 };
  if (m.includes("platinum")) return { color: "#e8eef2", roughness: 0.04, metalness: 1.0  };
  if (m.includes("silver"))   return { color: "#c8d4dc", roughness: 0.10, metalness: 0.90 };
  return                             { color: "#d4af37", roughness: 0.07, metalness: 0.96 };
}

function stoneProps(stone: string) {
  const s = (stone || "").toLowerCase();
  if (s.includes("ruby"))     return { color: "#cc1a3a", emissive: "#4a0010" };
  if (s.includes("emerald"))  return { color: "#0d7a5f", emissive: "#002a1a" };
  if (s.includes("sapphire")) return { color: "#1a3acc", emissive: "#00083a" };
  if (s.includes("amethyst")) return { color: "#8b3fa8", emissive: "#2a0038" };
  return                             { color: "#e8f0ff", emissive: "#101828" };
}

function RingModel({ design, variant }: { design?: DesignSpec | null; variant?: ImageVariant | null }) {
  const ref = useRef<THREE.Group>(null);
  const m = metalProps(design?.metal || "");
  const s = stoneProps(design?.stone || "");

  // Adjust rotation speed based on selected variant's style
  const rotationSpeed = variant?.metadata?.style_id === "detail" ? 0.8 : 0.38;

  useFrame((state) => {
    if (!ref.current) return;
    ref.current.rotation.y = state.clock.elapsedTime * rotationSpeed;
    ref.current.position.y = Math.sin(state.clock.elapsedTime * 0.75) * 0.045;
  });

  return (
    <group ref={ref} rotation={[Math.PI / 2.2, 0, 0]}>
      {/* Band */}
      <mesh castShadow>
        <torusGeometry args={[1.15, 0.21, 64, 256]} />
        <meshStandardMaterial color={m.color} metalness={m.metalness} roughness={m.roughness} envMapIntensity={2.8} />
      </mesh>
      {/* Prong posts */}
      {[0, Math.PI / 2, Math.PI, (3 * Math.PI) / 2].map((a, i) => (
        <mesh key={i} position={[Math.cos(a) * 0.26, Math.sin(a) * 0.26, 0.36]} castShadow>
          <cylinderGeometry args={[0.022, 0.022, 0.2, 8]} />
          <meshStandardMaterial color={m.color} metalness={m.metalness} roughness={m.roughness} />
        </mesh>
      ))}
      {/* Stone */}
      <mesh position={[0, 0, 0.5]} castShadow>
        <octahedronGeometry args={[0.28, 2]} />
        <meshStandardMaterial
          color={s.color} emissive={s.emissive} emissiveIntensity={0.65}
          metalness={0.1} roughness={0.02} transparent opacity={0.92} envMapIntensity={3.2}
        />
      </mesh>
      <pointLight position={[0, 0, 0.85]} intensity={0.9} color={s.color} distance={3} />
    </group>
  );
}

function NecklaceModel({ design, variant }: { design?: DesignSpec | null; variant?: ImageVariant | null }) {
  // simplified necklace placeholder model
  return (
    <group rotation={[Math.PI / 2.2, 0, 0]}>
      <mesh>
        <torusGeometry args={[1.6, 0.08, 32, 200]} />
        <meshStandardMaterial color={ (design?.metal && design.metal.includes("rose")) ? "#e8b4a0" : "#d4af37" } metalness={0.95} roughness={0.08} />
      </mesh>
      <mesh position={[0, 0, 0.6]}> 
        <sphereGeometry args={[0.18, 16, 8]} />
        <meshStandardMaterial color="#e8f0ff" metalness={0.1} roughness={0.02} />
      </mesh>
    </group>
  );
}

function BraceletModel({ design, variant }: { design?: DesignSpec | null; variant?: ImageVariant | null }) {
  return (
    <group rotation={[Math.PI / 2.2, 0, 0]}>
      <mesh>
        <torusGeometry args={[1.3, 0.15, 64, 256]} />
        <meshStandardMaterial color={ (design?.metal && design.metal.includes("white")) ? "#dce8f0" : "#d4af37" } metalness={0.95} roughness={0.08} />
      </mesh>
    </group>
  );
}

function EarringsModel({ design, variant }: { design?: DesignSpec | null; variant?: ImageVariant | null }) {
  return (
    <group rotation={[Math.PI / 2.2, 0, 0]}>
      <mesh position={[-0.5, 0, 0.25]}> <sphereGeometry args={[0.18, 16, 8]} /> <meshStandardMaterial color="#e8f0ff" /> </mesh>
      <mesh position={[0.5, 0, 0.25]}> <sphereGeometry args={[0.18, 16, 8]} /> <meshStandardMaterial color="#e8f0ff" /> </mesh>
    </group>
  );
}

function Floor() {
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -1.85, 0]} receiveShadow>
      <planeGeometry args={[20, 20]} />
      <meshStandardMaterial color="#080810" metalness={0.7} roughness={0.9} />
    </mesh>
  );
}

export function Preview3D({ designSpec, selectedImage }: { designSpec?: DesignSpec | null; selectedImage?: ImageVariant | null }) {
  return (
    <div className="relative w-full overflow-hidden rounded-2xl" style={{ height: 340, background: "var(--obsidian)" }}>
      <div className="absolute inset-0 pointer-events-none"
        style={{ background: "radial-gradient(ellipse 60% 40% at 50% 30%, rgba(201,168,76,.06) 0%, transparent 70%)" }} />
      <Canvas shadows camera={{ position: [0, 0.5, 4.5], fov: 40 }} gl={{ antialias: true, alpha: true }}>
        <color attach="background" args={["#080810"]} />
        <fog attach="fog" args={["#080810", 9, 22]} />
        <ambientLight intensity={0.28} />
        <directionalLight position={[4, 6, 4]} intensity={1.9} castShadow color="#fff8e8" shadow-mapSize={[1024, 1024]} />
        <spotLight position={[-4, 5, 3]} angle={0.3} intensity={1.3} penumbra={0.8} color="#e8d8b0" castShadow />
        <pointLight position={[0, 3, -3]} intensity={0.5} color="#c9a84c" />
        <Environment preset="studio" />
        {(() => {
          const t = (designSpec?.jewelry_type || "").toLowerCase();
          if (t.includes("necklace")) return <NecklaceModel design={designSpec} variant={selectedImage} />;
          if (t.includes("bracelet")) return <BraceletModel design={designSpec} variant={selectedImage} />;
          if (t.includes("earring") || t.includes("earrings")) return <EarringsModel design={designSpec} variant={selectedImage} />;
          return <RingModel design={designSpec} variant={selectedImage} />;
        })()}
        <Floor />
        <OrbitControls enablePan={false} enableZoom={false}
          minPolarAngle={Math.PI / 4} maxPolarAngle={Math.PI / 1.8} autoRotate={false} />
      </Canvas>
      <div className="absolute bottom-3 right-4 pointer-events-none">
        <span className="label" style={{ opacity: .45, fontSize: ".58rem" }}>Interactive 3D · Drag to rotate</span>
      </div>
    </div>
  );
}
