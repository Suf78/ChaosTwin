"use client";

import React, { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { ArrowDown, Cpu, Sparkles, Activity, Layers, Sliders, Play, Pause } from "lucide-react";

interface ThreeHeroSceneProps {
  onExploreDemo: () => void;
}

export function ThreeHeroScene({ onExploreDemo }: ThreeHeroSceneProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const [progress, setProgress] = useState<number>(0.45);
  const [isAutoPlaying, setIsAutoPlaying] = useState<boolean>(true);
  const progressRef = useRef<number>(0.45);

  useEffect(() => {
    progressRef.current = progress;
  }, [progress]);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    // Scene, Camera, Renderer
    const width = container.clientWidth || 1000;
    const height = container.clientHeight || 500;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0a0d12);
    scene.fog = new THREE.FogExp2(0x0a0d12, 0.015);

    const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000);
    // 55 degree tilted top-down angle
    camera.position.set(0, 34, 28);
    camera.lookAt(0, 0, 0);

    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.75));
    renderer.shadowMap.enabled = false;
    container.appendChild(renderer.domElement);

    // ── Lighting ──
    const ambientLight = new THREE.AmbientLight(0x1f2837, 2.5);
    scene.add(ambientLight);

    const rimLight = new THREE.DirectionalLight(0x35d6e6, 2.0);
    rimLight.position.set(-20, 40, -10);
    scene.add(rimLight);

    const amberLight = new THREE.DirectionalLight(0xffa73b, 1.2);
    amberLight.position.set(20, 30, 20);
    scene.add(amberLight);

    // ── 3D Road Junction Geometry ──
    // Ground base
    const groundGeo = new THREE.PlaneGeometry(160, 160);
    const groundMat = new THREE.MeshBasicMaterial({ color: 0x0a0d12 });
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = -0.05;
    scene.add(ground);

    // Asphalt roads (N-S and E-W)
    const roadMat = new THREE.MeshStandardMaterial({ color: 0x141a24, roughness: 0.8 });
    const roadNS = new THREE.Mesh(new THREE.PlaneGeometry(16, 140), roadMat);
    roadNS.rotation.x = -Math.PI / 2;
    scene.add(roadNS);

    const roadEW = new THREE.Mesh(new THREE.PlaneGeometry(140, 16), roadMat);
    roadEW.rotation.x = -Math.PI / 2;
    scene.add(roadEW);

    // Center Junction Box
    const boxMat = new THREE.MeshStandardMaterial({ color: 0x171e29 });
    const centerBox = new THREE.Mesh(new THREE.PlaneGeometry(16, 16), boxMat);
    centerBox.rotation.x = -Math.PI / 2;
    centerBox.position.y = 0.01;
    scene.add(centerBox);

    // Road Markings (Stop lines & lane dividers)
    const lineMat = new THREE.MeshBasicMaterial({ color: 0x2a3446 });
    const yellowLineMat = new THREE.MeshBasicMaterial({ color: 0xffa73b });

    const createDashedLane = (startX: number, startZ: number, endX: number, endZ: number) => {
      const lineGeo = new THREE.BufferGeometry().setFromPoints([
        new THREE.Vector3(startX, 0.02, startZ),
        new THREE.Vector3(endX, 0.02, endZ),
      ]);
      const line = new THREE.Line(lineGeo, lineMat);
      scene.add(line);
    };

    // Sublane divider lines
    createDashedLane(-4, -65, -4, -8);
    createDashedLane(4, -65, 4, -8);
    createDashedLane(-4, 8, -4, 65);
    createDashedLane(4, 8, 4, 65);
    createDashedLane(-65, -4, -8, -4);
    createDashedLane(-65, 4, -8, 4);
    createDashedLane(8, -4, 65, -4);
    createDashedLane(8, 4, 65, 4);

    // Stop lines (glowing amber/cyan)
    const stopLineMat = new THREE.MeshBasicMaterial({ color: 0x35d6e6 });
    const stopNS1 = new THREE.Mesh(new THREE.BoxGeometry(15, 0.05, 0.5), stopLineMat);
    stopNS1.position.set(0, 0.03, -8.2);
    scene.add(stopNS1);

    const stopNS2 = new THREE.Mesh(new THREE.BoxGeometry(15, 0.05, 0.5), stopLineMat);
    stopNS2.position.set(0, 0.03, 8.2);
    scene.add(stopNS2);

    const stopEW1 = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.05, 15), stopLineMat);
    stopEW1.position.set(-8.2, 0.03, 0);
    scene.add(stopEW1);

    const stopEW2 = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.05, 15), stopLineMat);
    stopEW2.position.set(8.2, 0.03, 0);
    scene.add(stopEW2);

    // ── 3D Traffic Signal Heads ──
    const signalGeo = new THREE.BoxGeometry(0.8, 3.2, 0.8);
    const signalBodyMat = new THREE.MeshStandardMaterial({ color: 0x1f2837 });
    const lightGreenMat = new THREE.MeshBasicMaterial({ color: 0x4ade80 });
    const lightRedMat = new THREE.MeshBasicMaterial({ color: 0xff6a3d });

    const signals = [
      { x: -9.5, z: -9.5, rot: 0 },
      { x: 9.5, z: -9.5, rot: Math.PI / 2 },
      { x: 9.5, z: 9.5, rot: Math.PI },
      { x: -9.5, z: 9.5, rot: -Math.PI / 2 },
    ];

    const signalMeshes: THREE.Mesh[] = [];
    signals.forEach((s) => {
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 6), signalBodyMat);
      pole.position.set(s.x, 3, s.z);
      scene.add(pole);

      const head = new THREE.Mesh(signalGeo, signalBodyMat);
      head.position.set(s.x, 5.5, s.z);
      head.rotation.y = s.rot;
      scene.add(head);

      const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.3, 8, 8), lightGreenMat);
      bulb.position.set(s.x, 5.5, s.z + 0.45);
      scene.add(bulb);
      signalMeshes.push(bulb);
    });

    // ── 3D Cyan Scan Line Plane ──
    const scanPlaneGeo = new THREE.BoxGeometry(0.4, 10, 100);
    const scanPlaneMat = new THREE.MeshBasicMaterial({
      color: 0x35d6e6,
      transparent: true,
      opacity: 0.35,
    });
    const scanPlane = new THREE.Mesh(scanPlaneGeo, scanPlaneMat);
    scanPlane.position.set(0, 5, 0);
    scene.add(scanPlane);

    // ── 3D Vehicles (Instanced representation) ──
    interface Vehicle3D {
      mesh: THREE.Mesh;
      wireMesh: THREE.Mesh;
      axis: "z" | "x";
      direction: 1 | -1;
      basePos: THREE.Vector3;
      speed: number;
      laneOffset: number;
      chaosJitter: number;
      type: "car" | "motorcycle" | "auto" | "bus" | "truck";
    }

    const amberMat = new THREE.MeshStandardMaterial({
      color: 0xffa73b,
      roughness: 0.4,
      metalness: 0.2,
    });
    const cyanWireMat = new THREE.MeshBasicMaterial({
      color: 0x35d6e6,
      wireframe: true,
    });
    const cyanSolidMat = new THREE.MeshStandardMaterial({
      color: 0x35d6e6,
      roughness: 0.3,
      metalness: 0.5,
    });

    const geometries = {
      bus: new THREE.BoxGeometry(1.8, 1.4, 4.6),
      car: new THREE.BoxGeometry(1.6, 1.0, 3.2),
      auto: new THREE.BoxGeometry(1.3, 1.1, 2.2),
      motorcycle: new THREE.BoxGeometry(0.5, 0.8, 1.5),
      truck: new THREE.BoxGeometry(2.0, 1.7, 5.2),
    };

    const vehicles: Vehicle3D[] = [];
    const vehicleTypes: (keyof typeof geometries)[] = ["car", "motorcycle", "auto", "motorcycle", "car", "bus", "truck"];
    const totalVehicles = 48;

    for (let i = 0; i < totalVehicles; i++) {
      const type = vehicleTypes[i % vehicleTypes.length];
      const geo = geometries[type];
      const mesh = new THREE.Mesh(geo, amberMat.clone());
      const wireMesh = new THREE.Mesh(geo, cyanWireMat);
      mesh.add(wireMesh);

      const isNS = i % 2 === 0;
      const direction: 1 | -1 = i % 4 < 2 ? 1 : -1;
      const laneOffset = direction === 1 ? 3.5 : -3.5;
      const initialCoord = (Math.random() - 0.5) * 110;

      const pos = isNS
        ? new THREE.Vector3(laneOffset, geo.parameters.height / 2, initialCoord)
        : new THREE.Vector3(initialCoord, geo.parameters.height / 2, laneOffset);

      mesh.position.copy(pos);
      if (!isNS) mesh.rotation.y = Math.PI / 2;
      if (direction === -1) mesh.rotation.y += Math.PI;

      scene.add(mesh);

      vehicles.push({
        mesh,
        wireMesh,
        axis: isNS ? "z" : "x",
        direction,
        basePos: pos.clone(),
        speed: 0.18 + Math.random() * 0.12,
        laneOffset,
        chaosJitter: (Math.random() - 0.5) * 3.5,
        type,
      });
    }

    // ── Animation Loop ──
    let animId: number;
    let clock = new THREE.Clock();

    const animate = () => {
      animId = requestAnimationFrame(animate);
      const delta = clock.getDelta();
      const elapsed = clock.getElapsedTime();

      // Current progress
      const p = progressRef.current;
      const scanX = (p - 0.5) * 80;
      scanPlane.position.x = scanX;
      scanPlane.visible = p > 0.25 && p < 0.85;

      // Update signal lights
      const isNSGreen = Math.sin(elapsed * 0.8) > 0;
      signalMeshes[0].material = isNSGreen ? lightGreenMat : lightRedMat;
      signalMeshes[2].material = isNSGreen ? lightGreenMat : lightRedMat;
      signalMeshes[1].material = !isNSGreen ? lightGreenMat : lightRedMat;
      signalMeshes[3].material = !isNSGreen ? lightGreenMat : lightRedMat;

      // Move 3D Vehicles
      vehicles.forEach((veh) => {
        // Move along axis
        const axisCoord = veh.axis === "z" ? veh.mesh.position.z : veh.mesh.position.x;
        let newCoord = axisCoord + veh.speed * veh.direction;

        // Wrap around junction bounds
        if (newCoord > 65) newCoord = -65;
        if (newCoord < -65) newCoord = 65;

        // Phase 1 (Chaos: 0.0 - 0.3): Jitter and erratic lane drifting
        // Phase 2 (Scan: 0.3 - 0.55): Sweep transition
        // Phase 3 & 4 (Twin & Order: 0.55 - 1.0): Snap to clean lanes, orderly platoon
        const isBehindScan = veh.mesh.position.x < scanX || p >= 0.75;
        const chaosBlend = Math.max(0, 1 - p * 1.5);

        if (veh.axis === "z") {
          veh.mesh.position.z = newCoord;
          // Lateral deviation
          const targetX = veh.laneOffset + (Math.sin(elapsed * 2 + veh.speed * 10) * veh.chaosJitter * chaosBlend);
          veh.mesh.position.x = THREE.MathUtils.lerp(veh.mesh.position.x, targetX, 0.08);
        } else {
          veh.mesh.position.x = newCoord;
          const targetZ = veh.laneOffset + (Math.sin(elapsed * 2 + veh.speed * 10) * veh.chaosJitter * chaosBlend);
          veh.mesh.position.z = THREE.MathUtils.lerp(veh.mesh.position.z, targetZ, 0.08);
        }

        // Material transition: Amber chaos -> Cyan twin
        if (isBehindScan) {
          (veh.mesh.material as THREE.MeshStandardMaterial).color.setHex(0x35d6e6);
          veh.wireMesh.visible = p < 0.7; // Wireframe during scan/twin phase
        } else {
          (veh.mesh.material as THREE.MeshStandardMaterial).color.setHex(0xffa73b);
          veh.wireMesh.visible = false;
        }
      });

      // Camera motion: slow subtle drift
      camera.position.x = Math.sin(elapsed * 0.15) * 2;
      camera.lookAt(0, 0, 0);

      renderer.render(scene, camera);
    };

    animate();

    // Resize handler
    const handleResize = () => {
      if (!container) return;
      const w = container.clientWidth;
      const h = container.clientHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };
    window.addEventListener("resize", handleResize);

    return () => {
      window.removeEventListener("resize", handleResize);
      cancelAnimationFrame(animId);
      renderer.dispose();
      if (renderer.domElement.parentElement) {
        renderer.domElement.parentElement.removeChild(renderer.domElement.parentElement);
      }
    };
  }, []);

  // Auto-play progress slider cycle
  useEffect(() => {
    if (!isAutoPlaying) return;
    const interval = setInterval(() => {
      setProgress((prev) => {
        const next = prev + 0.004;
        return next > 1.0 ? 0.05 : next;
      });
    }, 40);
    return () => clearInterval(interval);
  }, [isAutoPlaying]);

  // Derived phase information based on FRONTEND_DESIGN.md Section 8
  const currentPhase =
    progress < 0.3
      ? { title: "Phase 1: Chaos", quote: "This is a real junction.", color: "text-reality", delay: "48.6s", status: "Unstructured Traffic" }
      : progress < 0.55
      ? { title: "Phase 2: Scan", quote: "ChaosTwin sees every vehicle.", color: "text-twin", delay: "41.2s", status: "Meta SAM 3.1 Streaming" }
      : progress < 0.8
      ? { title: "Phase 3: Digital Twin", quote: "Then it builds a living twin.", color: "text-twin", delay: "33.5s", status: "SUMO Sublane Sim Sync" }
      : { title: "Phase 4: Order", quote: "And finds a better signal plan.", color: "text-good", delay: "26.4s (-45.7%)", status: "AI Plan Deployed" };

  return (
    <section className="relative border-b border-line overflow-hidden pt-8 pb-10 bg-bg0">
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        {/* Top Badges */}
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-mono bg-bg2 border border-line text-twin">
              <Cpu className="w-3.5 h-3.5" /> Meta SAM 3.1 + Muse Spark
            </span>
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-mono bg-bg2 border border-line text-reality">
              <Activity className="w-3.5 h-3.5" /> 3D WebGL Digital Twin
            </span>
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-mono bg-bg2 border border-line text-agent">
              <Sparkles className="w-3.5 h-3.5" /> AI Traffic Signal Optimizer
            </span>
          </div>

          <button
            onClick={() => setIsAutoPlaying(!isAutoPlaying)}
            className="px-3 py-1 rounded text-xs font-mono bg-bg2 border border-line text-text-mid hover:text-text-hi flex items-center gap-1.5 transition"
          >
            {isAutoPlaying ? <Pause className="w-3 h-3" /> : <Play className="w-3 h-3" />}
            {isAutoPlaying ? "Pause 3D Timeline" : "Play 3D Timeline"}
          </button>
        </div>

        {/* Headline & Specs Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center mb-6">
          <div className="lg:col-span-7">
            <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight text-text-hi leading-tight">
              Chaos<span className="text-twin">Twin</span>
            </h1>
            <p className="mt-2 text-lg text-text-mid max-w-2xl font-normal leading-relaxed">
              Watch a plain traffic video of a messy Indian junction turn into a high-fidelity 3D digital twin.
              Let AI simulate, calibrate, and score signal plans before touching real asphalt.
            </p>

            <div className="mt-5 flex flex-wrap items-center gap-3">
              <button
                onClick={onExploreDemo}
                className="px-5 py-2.5 rounded bg-twin text-bg0 font-bold text-sm hover:opacity-90 transition shadow-lg shadow-twin/10 flex items-center gap-2"
              >
                Launch Demo Workspace <ArrowDown className="w-4 h-4" />
              </button>
              <a
                href="#live-cockpit"
                className="px-4 py-2.5 rounded bg-bg2 border border-line text-text-hi text-sm font-medium hover:border-text-mid transition flex items-center gap-2"
              >
                <Sliders className="w-4 h-4 text-agent" /> Meta &amp; Modal Live Action
              </a>
            </div>
          </div>

          <div className="lg:col-span-5 bg-bg1 border border-line rounded-lg p-4 font-mono text-xs space-y-2.5 shadow-xl">
            <div className="flex justify-between border-b border-line/60 pb-2">
              <span className="text-text-lo">3D HERO TIMELINE</span>
              <span className={`font-bold ${currentPhase.color}`}>{currentPhase.title.toUpperCase()}</span>
            </div>
            <div className="text-sm font-serif italic text-text-hi border-l-2 border-twin pl-2 py-0.5">
              &ldquo;{currentPhase.quote}&rdquo;
            </div>
            <div className="flex justify-between pt-1">
              <span className="text-text-lo">Pipeline State:</span>
              <span className="text-text-hi font-medium">{currentPhase.status}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-text-lo">Average Delay:</span>
              <span className="text-good font-bold">{currentPhase.delay}</span>
            </div>
          </div>
        </div>

        {/* 3D WebGL Canvas Container */}
        <div className="relative rounded-lg border border-line overflow-hidden bg-bg0 shadow-2xl h-[380px] sm:h-[460px]">
          <div ref={containerRef} className="w-full h-full block" />

          {/* 3D Scene HUD Overlay */}
          <div className="absolute top-3 left-3 bg-bg0/85 backdrop-blur px-3 py-1.5 rounded border border-line font-mono text-xs text-text-hi flex items-center gap-3">
            <span className="w-2 h-2 rounded-full bg-good animate-pulse" />
            <span>WebGL 3D PERSPECTIVE (55° TILT)</span>
            <span className="text-text-lo hidden sm:inline">| Dusk Ambient Lighting</span>
          </div>

          <div className="absolute top-3 right-3 bg-bg0/85 backdrop-blur px-3 py-1.5 rounded border border-line font-mono text-xs flex items-center gap-2">
            <span className="text-reality font-bold">● Reality</span>
            <span className="text-text-lo">→</span>
            <span className="text-twin font-bold">● Digital Twin</span>
          </div>

          {/* Bottom Interactive Progress Bar & Phase Stepper */}
          <div className="absolute bottom-3 left-3 right-3 bg-bg1/90 backdrop-blur border border-line rounded-lg p-3 flex flex-col gap-2">
            <div className="flex items-center justify-between text-xs font-mono">
              <div className="flex items-center gap-2">
                <span className="text-text-lo">PROGRESS:</span>
                <span className="font-bold text-twin">{(progress * 100).toFixed(0)}%</span>
              </div>
              <div className="flex items-center gap-3 text-[11px] text-text-lo hidden md:flex">
                <span className={progress < 0.3 ? "text-reality font-bold" : ""}>0.0 Chaos</span>
                <span>→</span>
                <span className={progress >= 0.3 && progress < 0.55 ? "text-twin font-bold" : ""}>0.3 Scan</span>
                <span>→</span>
                <span className={progress >= 0.55 && progress < 0.8 ? "text-twin font-bold" : ""}>0.6 Twin</span>
                <span>→</span>
                <span className={progress >= 0.8 ? "text-good font-bold" : ""}>1.0 Order</span>
              </div>
            </div>

            <input
              type="range"
              min="0"
              max="1"
              step="0.005"
              value={progress}
              onChange={(e) => {
                setIsAutoPlaying(false);
                setProgress(parseFloat(e.target.value));
              }}
              className="w-full accent-twin cursor-pointer h-1.5 bg-bg3 rounded"
            />
          </div>
        </div>
      </div>
    </section>
  );
}
