"use client";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useEffect, useRef, useState, type PointerEvent, type RefObject } from "react";
import type { PerspectiveCamera } from "three";
import { sound } from "@/audio/sound";
import { useDoll, useGame, useOutfit } from "@/state/game";
import type { Universe } from "@/universes/types";
import { Director, type Frame } from "./director";

export type DirectorRef = RefObject<Director | null>;
interface Props { world: Universe; director: DirectorRef; frame: Frame; onProgress: (n: number) => void; onReady: () => void; onError: (m: string) => void }

function Scene({ world, director, frame, onProgress, onReady, onError }: Props) {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene), camera = useThree((s) => s.camera), size = useThree((s) => s.size);
  const quality = useGame((g) => g.save.settings.quality), backdrop = useGame((g) => g.save.progress[world.id]?.backdrop);
  const doll = useDoll(), outfit = useOutfit(), [loaded, setLoaded] = useState(0);
  useEffect(() => {
    const d = new Director(gl, scene, camera as PerspectiveCamera, world, quality, matchMedia("(prefers-reduced-motion: reduce)").matches);
    director.current = d; let live = true;
    d.load((n) => live && onProgress(n * 0.9)).then(() => live && setLoaded((n) => n + 1)).catch((e) => { console.error(e); if (live) onError("This world could not be loaded. Check your connection and try again."); });
    return () => { live = false; if (director.current === d) director.current = null; d.dispose(); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [world, quality]);
  useEffect(() => { director.current?.setBackdrop(backdrop); }, [backdrop, loaded, quality, world, director]);
  useEffect(() => { if (director.current) director.current.frame = frame; }, [frame, loaded, director]);
  useEffect(() => {
    const d = director.current; if (!loaded || !d) return;
    d.show(doll, outfit).then(() => { onProgress(1); onReady(); }).catch((e) => { console.error(e); onReady(); onError("That piece could not be loaded. Tap it again to retry."); });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [loaded, doll, outfit]);
  useFrame((_s, dt) => director.current?.frameTick(dt, size.width, size.height), 1); // priority 1: the director renders
  return null;
}

/** The 3D view and everything a mouse, finger or keyboard can do to it. */
export function World(p: Props) {
  const d = p.director, touches = useRef(new Map<number, { x: number; y: number }>()), gesture = useRef({ v: 0, t: 0, span: 0, moved: 0 });
  const down = (e: PointerEvent) => { e.currentTarget.setPointerCapture(e.pointerId); touches.current.set(e.pointerId, { x: e.clientX, y: e.clientY }); gesture.current = { v: 0, t: e.timeStamp, span: span(), moved: 0 }; d.current?.fling(0); };
  const span = () => { const [a, b] = [...touches.current.values()]; return a && b ? Math.hypot(a.x - b.x, a.y - b.y) : 0; };
  const move = (e: PointerEvent) => {
    const g = gesture.current, last = touches.current.get(e.pointerId);
    const box = e.currentTarget.getBoundingClientRect(); d.current?.look(((e.clientX - box.left) / box.width) * 2 - 1, 1 - ((e.clientY - box.top) / box.height) * 2);
    if (!last) return;
    const dx = e.clientX - last.x, dy = e.clientY - last.y; touches.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (touches.current.size === 2) { const s = span(); if (g.span) d.current?.zoomBy((s - g.span) / 260); g.span = s; return; }
    if (touches.current.size > 2) return;
    const turn = dx * 0.0095; d.current?.turn(turn); d.current?.raise(dy * 0.006); g.moved += Math.abs(dx) + Math.abs(dy);
    const dt = Math.max(1, e.timeStamp - g.t) / 1000; g.v = g.v * 0.6 + (turn / dt) * 0.4; g.t = e.timeStamp;
  };
  const up = (e: PointerEvent) => { const one = touches.current.size === 1; touches.current.delete(e.pointerId); if (one && e.timeStamp - gesture.current.t < 60) d.current?.fling(gesture.current.v); gesture.current.span = 0; };
  const twirl = () => { const a = d.current?.doll?.animator; if (a) { a.perform("twirl"); sound.play("whoosh"); } };
  return (
    <div className="world" role="img" tabIndex={0} aria-label="Your doll. Drag or use the left and right arrow keys to turn, plus and minus to zoom, Enter to twirl."
      onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up} onDoubleClick={twirl} onWheel={(e) => d.current?.zoomBy(-e.deltaY * 0.0011)}
      onKeyDown={(e) => {
        const q = d.current; if (!q) return;
        const act: Record<string, () => void> = { ArrowLeft: () => q.turn(-0.3), ArrowRight: () => q.turn(0.3), ArrowUp: () => q.raise(0.15), ArrowDown: () => q.raise(-0.15), "+": () => q.zoomBy(0.12), "=": () => q.zoomBy(0.12), "-": () => q.zoomBy(-0.12), Enter: twirl, Home: () => q.resetView() };
        if (act[e.key] && !e.ctrlKey && !e.metaKey) { e.preventDefault(); act[e.key](); }
      }}>
      <Canvas gl={{ antialias: false, alpha: false, powerPreference: "high-performance" }} frameloop="always" dpr={1}><Scene {...p} /></Canvas>
    </div>
  );
}
