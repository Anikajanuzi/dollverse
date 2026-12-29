"use client";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useEffect, useRef, useState, type PointerEvent, type RefObject } from "react";
import type { PerspectiveCamera } from "three";
import { sound } from "@/audio/sound";
import { HAIR_NAMES } from "@/core/looks";
import { MissingPieces } from "@/engine/doll";
import { useDoll, useGame, useOutfit } from "@/state/game";
import { garment } from "@/universes/registry";
import { placeOf, type Universe } from "@/universes/types";
import { Director, type Frame } from "./director";

/** Milliseconds the curtains need to close; the same as in globals.css. */
const CURTAIN = 650;
export type DirectorRef = RefObject<Director | null>;
export interface Trouble { message: string; detail?: string; slow?: boolean; /** What "Try again" does, when it is not dressing the doll. */ again?: () => void }
interface Props { world: Universe; director: DirectorRef; frame: Frame; onProgress: (n: number) => void; onReady: () => void; onBusy: (b: boolean) => void; onError: (t: Trouble) => void; /** The name of the room she is walking to, or null once she is there. */ onTravel: (room: string | null) => void; retry: number }

function Scene({ world, director, frame, onProgress, onReady, onBusy, onError, onTravel, retry }: Props) {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene), camera = useThree((s) => s.camera), size = useThree((s) => s.size);
  const quality = useGame((g) => g.save.settings.quality), backdrop = useGame((g) => g.save.progress[world.id]?.backdrop);
  const doll = useDoll(), outfit = useOutfit(), [loaded, setLoaded] = useState(0), turn = useRef(0), tried = useRef(retry);
  useEffect(() => {
    const d = new Director(gl, scene, camera as PerspectiveCamera, world, quality, matchMedia("(prefers-reduced-motion: reduce)").matches, backdrop);
    director.current = d; let live = true;
    d.onTrouble = (detail) => live && onError({ message: "Your graphics card could not draw part of this scene.", detail, slow: true });
    d.load((n) => live && onProgress(n * 0.95)).then(() => live && setLoaded((n) => n + 1)).catch((e) => { console.error(e); if (live) onError({ message: "This world could not be loaded.", detail: String(e?.message ?? e).replace(/https?:\S*\//g, "").slice(0, 160) }); });
    const lost = (e: Event) => { e.preventDefault(); if (live) onError({ message: "Your graphics card stopped drawing the game.", detail: "graphics context lost", slow: true }); };
    gl.domElement.addEventListener("webglcontextlost", lost);
    return () => { live = false; gl.domElement.removeEventListener("webglcontextlost", lost); if (director.current === d) director.current = null; d.dispose(); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [world, quality]);
  useEffect(() => {
    const d = director.current; if (!d || !loaded) return;
    const { room, backdrop: b } = placeOf(world, backdrop); let live = true;
    if (d.place.room === room.id) { void d.setBackdrop(b.id); onTravel(null); return; }
    onTravel(room.name);
    const walk = setTimeout(() => d.setBackdrop(b.id).then(() => live && onTravel(null)).catch((e) => {
      console.error(e); if (!live) return; onTravel(null); useGame.getState().setBackdrop(d.place.backdrop);
      onError({ message: `${room.name} could not be opened. Please try again.`, detail: String(e?.message ?? e).replace(/https?:\S*\//g, "").slice(0, 160), again: () => useGame.getState().setBackdrop(b.id) });
    }), CURTAIN);
    return () => { live = false; clearTimeout(walk); };
  }, [backdrop, loaded, quality, world, director, onTravel, onError]);
  useEffect(() => { if (director.current) director.current.frame = frame; }, [frame, loaded, director]);
  useEffect(() => {
    const d = director.current; if (!loaded || !d) return;
    const mine = ++turn.current, again = tried.current !== retry; tried.current = retry;
    const wait = setTimeout(() => onBusy(true), 250);
    (again ? d.retry(doll, outfit) : d.show(doll, outfit)).catch((e) => {
      console.error(e); const names = e instanceof MissingPieces ? e.ids.map((id) => garment(id)?.name ?? HAIR_NAMES[id] ?? id).join(", ") : "";
      if (mine === turn.current) onError({ message: names ? `Could not load: ${names}.` : "Your doll could not be shown.", detail: names ? undefined : String(e?.message ?? e).slice(0, 160) });
    }).finally(() => { clearTimeout(wait); if (mine === turn.current) onBusy(false); onProgress(1); onReady(); });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [loaded, doll, outfit, retry]);
  const petsMove = useGame((g) => g.save.settings.petsMove); useEffect(() => { if (director.current) director.current.petsMove = petsMove; }, [petsMove, loaded, director]);
  useFrame((_s, dt) => director.current?.frameTick(dt, size.width, size.height), 1); // priority 1: the director renders
  return null;
}

/** Asks for 3D once and hands it straight back, so a browser without it gets an explanation instead of an endless curtain. */
function has3D() {
  try { const c = document.createElement("canvas").getContext("webgl2"); c?.getExtension("WEBGL_lose_context")?.loseContext(); return !!c; } catch { return false; }
}

/** The 3D view and everything a mouse, finger or keyboard can do to it. */
export function World(p: Props) {
  const [able] = useState(has3D), { onError } = p;
  useEffect(() => { if (!able) onError({ message: "This browser is not letting the game use 3D graphics. Try opening it in Chrome, Edge or Safari, or turn on hardware acceleration in the browser's settings.", detail: "WebGL 2 is unavailable" }); }, [able, onError]);
  const d = p.director, touches = useRef(new Map<number, { x: number; y: number }>()), gesture = useRef({ v: 0, t: 0, span: 0, moved: 0 });
  const down = (e: PointerEvent) => { e.currentTarget.setPointerCapture(e.pointerId); touches.current.set(e.pointerId, { x: e.clientX, y: e.clientY }); gesture.current = { v: 0, t: e.timeStamp, span: span(), moved: 0 }; d.current?.fling(0); };
  const span = () => { const [a, b] = [...touches.current.values()]; return a && b ? Math.hypot(a.x - b.x, a.y - b.y) : 0; };
  const move = (e: PointerEvent) => {
    const g = gesture.current, last = touches.current.get(e.pointerId);
    const box = e.currentTarget.getBoundingClientRect(); d.current?.look(((e.clientX - box.left) / box.width) * 2 - 1, 1 - ((e.clientY - box.top) / box.height) * 2);
    if (!last) { if (e.pointerType === "mouse") (e.currentTarget as HTMLElement).style.cursor = d.current?.over(...spot(e)) ? "pointer" : ""; return; }
    const dx = e.clientX - last.x, dy = e.clientY - last.y; touches.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (touches.current.size === 2) { const s = span(); if (g.span) d.current?.zoomBy((s - g.span) / 260); g.span = s; return; }
    if (touches.current.size > 2) return;
    const turn = dx * 0.0095; d.current?.turn(turn); d.current?.raise(dy * 0.006); g.moved += Math.abs(dx) + Math.abs(dy);
    const dt = Math.max(1, e.timeStamp - g.t) / 1000; g.v = g.v * 0.6 + (turn / dt) * 0.4; g.t = e.timeStamp;
  };
  const spot = (e: PointerEvent): [number, number] => { const b = e.currentTarget.getBoundingClientRect(); return [((e.clientX - b.left) / b.width) * 2 - 1, 1 - ((e.clientY - b.top) / b.height) * 2]; };
  const up = (e: PointerEvent) => { if (e.type === "pointerup" && touches.current.size === 1 && gesture.current.moved < 8) d.current?.tap(...spot(e)); const one = touches.current.size === 1; touches.current.delete(e.pointerId); if (one && e.timeStamp - gesture.current.t < 60) d.current?.fling(gesture.current.v); gesture.current.span = 0; };
  const twirl = () => { const a = d.current?.doll?.animator; if (a) { a.perform("twirl"); sound.play("whoosh"); } };
  return (
    <div className="world" role="img" tabIndex={0} aria-label="Your doll. Drag or use the left and right arrow keys to turn, plus and minus to zoom, Enter to twirl."
      onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up} onDoubleClick={twirl} onWheel={(e) => d.current?.zoomBy(-e.deltaY * 0.0011)}
      onKeyDown={(e) => {
        const q = d.current; if (!q) return;
        const act: Record<string, () => void> = { ArrowLeft: () => q.turn(-0.3), ArrowRight: () => q.turn(0.3), ArrowUp: () => q.raise(0.15), ArrowDown: () => q.raise(-0.15), "+": () => q.zoomBy(0.12), "=": () => q.zoomBy(0.12), "-": () => q.zoomBy(-0.12), Enter: twirl, Home: () => q.resetView() };
        if (act[e.key] && !e.ctrlKey && !e.metaKey) { e.preventDefault(); act[e.key](); }
      }}>
      {able && <Canvas gl={{ antialias: false, alpha: false, powerPreference: "high-performance" }} frameloop="always" dpr={1}><Scene {...p} /></Canvas>}
    </div>
  );
}
