"use client";
import { Companion, type CompanionLook } from "@/engine/companion";
import { Things } from "@/engine/things";
import { useEffect, useRef } from "react";
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { DEFAULT_LOOK, mergeLook, type LookPatch } from "@/core/looks";
import { wornItems, type Outfit } from "@/core/types";
import { Doll } from "@/engine/doll";
import { Post } from "@/engine/post";
import { Stage } from "@/engine/stage";
import { universe } from "@/universes/registry";
import { placeOf } from "@/universes/types";

export interface Shot { touch?: string[]; after?: number; look?: LookPatch; outfit?: Outfit; pose?: string; expression?: string; style?: Record<string, number>; yaw?: number; at?: [number, number, number]; dist?: number; fov?: number; w: number; h: number; hideDoll?: boolean; bg?: string | null; settle?: number; look2?: [number, number]; pet?: CompanionLook; petAt?: [number, number, number]; petYaw?: number; noShadow?: boolean; onlyCharm?: boolean; set?: string; mood?: string; cam?: [number, number, number] }

export default function Lab() {
  const host = useRef<HTMLDivElement>(null);
  useEffect(() => {
    let dead = false;
    (async () => {
      const r = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
      r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
      host.current?.replaceChildren(r.domElement);
      const scene = new THREE.Scene();
      scene.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.16;
      const key = new THREE.DirectionalLight("#ffe2bd", 3.0); key.position.set(-1.5, 2.9, 2.7); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0005; key.shadow.normalBias = 0.02; key.shadow.radius = 5;
      Object.assign(key.shadow.camera, { left: -1.4, right: 1.4, top: 2, bottom: -1.2 });
      const rim = new THREE.DirectionalLight("#b9a4ff", 2.6); rim.position.set(2.4, 2.2, -2.2);
      const rim2 = new THREE.DirectionalLight("#ffb7dd", 1.4); rim2.position.set(-2.6, 1.8, -2);
      const fill = new THREE.HemisphereLight("#cfa9e8", "#6a3f6e", 0.75);
      scene.add(key, rim, rim2, fill);
      const cam = new THREE.PerspectiveCamera(26, 1, 0.05, 50);
      const doll = await Doll.create(); if (dead) return;
      scene.add(doll.root);
      let stage: Stage | null = null, stageOf = ""; const post = new Post(); let clock = 12; let things: Things | null = null, thingsOf = "";
      const pal = new Companion(); scene.add(pal.root);
      const api = {
        async shot(s: Shot) {
          r.setSize(s.w, s.h, false); r.domElement.style.width = s.w + "px"; r.domElement.style.height = s.h + "px";
          scene.background = s.bg === null ? null : new THREE.Color(s.bg ?? "#6d5a86");
          doll.setLook(mergeLook(DEFAULT_LOOK, s.look ?? {})); doll.setStyle(s.style ?? {}, true); if (s.set) doll.setSlip(universe(s.set).slip);
          await doll.setOutfit(s.outfit ?? {}, false);
          await new Promise((ok) => setTimeout(ok, 350)); // hair swaps in on its own
          const a = doll.animator; a.pose = s.pose ?? "dollbox"; a.expression = s.expression ?? "sweet"; a.yaw = s.yaw ?? 0; a.look.set(...(s.look2 ?? [0, 0]));
          for (let i = 0; i < (s.settle ?? 60); i++) doll.update(1 / 30);
          const at = s.at ?? [0, 0.9, 0], d = s.dist ?? 4.4; cam.fov = s.fov ?? 26; cam.aspect = s.w / s.h; cam.position.set(at[0], at[1] + 0.08 * d, at[2] + d); cam.lookAt(...at); cam.updateProjectionMatrix();
          const worn = new Set(wornItems(s.outfit ?? {}).map(([, x]) => x.id));
          doll.root.children.forEach((c) => { c.visible = !s.hideDoll || worn.has(c.name) || c.type === "Bone"; });
          await pal.set(s.pet ?? null); pal.moves = true; pal.home.set(...(s.petAt ?? [-0.72, 0, 0.34])); pal.root.position.copy(pal.home); pal.yaw = s.petYaw ?? 0.42; for (let q = 0; q < 60; q++) pal.update(2 + q / 60, 1 / 60); pal.present(!s.noShadow, !!s.onlyCharm);
          if (s.cam) { cam.position.set(...s.cam); cam.lookAt(...at); }
          if (s.set) {
            const { room: un, backdrop: m } = placeOf(universe(s.set), s.mood);
            if (!stage || stageOf !== un.id) { stage?.root.removeFromParent(); stage = new Stage(un.set.file, un.set.floor); un.set.dress?.(stage); scene.add(stage.root); stageOf = un.id; }
            stage.setMood(m.mood); await stage.loaded; await Promise.resolve(); stage.root.visible = true; for (const l of [key, rim, rim2, fill]) l.visible = false;
            stage.applyEnvironment(r, scene);
            if (thingsOf !== un.id) { things?.dispose(); things = new Things(un.set.file, un.things, false); scene.add(things.root); thingsOf = un.id; }
            await things!.loaded; things!.setNarrow(s.w / s.h < 0.8); things!.setPixels(s.h); things!.update(3, 0.02); for (const id of s.touch ?? []) things!.touch(id); for (let q = 0; q < (s.after ?? 0.8) * 50; q++) things!.update(3 + q / 50, 0.02); stage.update(clock, s.h); post.set(m.grade); post.setSize(s.w, s.h, 1); scene.background = null;
            r.shadowMap.needsUpdate = true; stage.reflect(r, scene, cam); post.render(r, scene, cam, clock); clock += 1;
          } else { if (stage) stage.root.visible = false; for (const l of [key, rim, rim2, fill]) l.visible = true; r.render(scene, cam); }
          return r.domElement.toDataURL("image/webp", 0.9);
        },
        /** Counts how much of the built-in slip can be seen from eight sides (below the head, where hair flickers), by changing its colour and comparing. */
        async probe(s: Shot) {
          await api.shot(s); const at = s.at ?? [0, 0.9, 0], d = s.dist ?? 4.4, c = document.createElement("canvas"); c.width = s.w; c.height = s.h; const g = c.getContext("2d", { willReadFrequently: true })!;
          const grab = (slip: string) => { doll.setSlip(slip); r.render(scene, cam); g.drawImage(r.domElement, 0, 0); return g.getImageData(0, 0, s.w, s.h); };
          const seen: number[] = [], views: string[] = [], where: number[][] = [];
          for (let i = 0; i < 8; i++) {
            const q = (i * Math.PI) / 4; cam.position.set(at[0] + Math.sin(q) * d, at[1] + 0.08 * d, at[2] + Math.cos(q) * d); cam.lookAt(...at); r.shadowMap.needsUpdate = true;
            const a = grab("#00c000"), b = grab("#c000c0"); let n = 0;
            for (let k = Math.floor(s.h * 0.2) * s.w * 4; k < a.data.length; k += 4) if (Math.abs(a.data[k] - b.data[k]) + Math.abs(a.data[k + 1] - b.data[k + 1]) + Math.abs(a.data[k + 2] - b.data[k + 2]) > 60) { n++; where.push([i, (k / 4) % s.w, Math.floor(k / 4 / s.w)]); }
            seen.push(n); views.push(r.domElement.toDataURL("image/webp", 0.8));
          }
          return { seen, views, where };
        },
      };
      (window as unknown as { lab: typeof api }).lab = api;
    })().catch((e) => console.error("lab", e));
    return () => { dead = true; };
  }, []);
  return <div ref={host} data-testid="lab" />;
}
