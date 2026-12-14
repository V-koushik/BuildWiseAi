import React, { useEffect, useRef, useState } from "react";
import htm from "htm";
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const html = htm.bind(React.createElement);

const ROOM_COLORS = {
  living: 0x38bdf8,
  kitchen: 0xf59e0b,
  bedroom: 0x818cf8,
  commercial: 0x2dd4bf,
  core: 0x94a3b8,
  parking: 0x475569,
};

const WALL_STYLE_OPTIONS = [
  { id: "solid_stucco", label: "Solid Painted Walls", opacity: 0.96, roughness: 0.72, metalness: 0.05 },
  { id: "brick_masonry", label: "Brick / Stone Walls", opacity: 0.98, roughness: 0.90, metalness: 0.02 },
  { id: "glass_curtain", label: "Glass Curtain Wall", opacity: 0.46, roughness: 0.15, metalness: 0.55 },
  { id: "xray_rooms", label: "Translucent X-Ray", opacity: 0.24, roughness: 0.30, metalness: 0.10 },
];

const WALL_SWATCHES = [
  { name: "Warm Cream", hex: "#f5e6d3" },
  { name: "Pure White", hex: "#f8fafc" },
  { name: "Sandstone", hex: "#d6b88d" },
  { name: "Terracotta", hex: "#c26d4a" },
  { name: "Slate Grey", hex: "#64748b" },
  { name: "Sky Glass", hex: "#0ea5e9" },
  { name: "Sage Green", hex: "#94b49f" },
];

const ROOF_SWATCHES = [
  { name: "Terracotta", hex: "#b91c1c" },
  { name: "Slate", hex: "#334155" },
  { name: "Charcoal", hex: "#0f172a" },
  { name: "Bronze", hex: "#78350f" },
];

const ACCENT_SWATCHES = [
  { name: "Dark Steel", hex: "#1e293b" },
  { name: "Sky Blue", hex: "#0284c7" },
  { name: "Warm Wood", hex: "#92400e" },
  { name: "Champagne", hex: "#d97706" },
];

function clearGroup(group) {
  while (group.children.length > 0) {
    const child = group.children[0];
    group.remove(child);
    if (child.geometry) child.geometry.dispose();
    if (child.material) {
      if (Array.isArray(child.material)) child.material.forEach((m) => m.dispose());
      else child.material.dispose();
    }
  }
}

export function BuildingViewer({ modelData, designSummary }) {
  const mountRef = useRef(null);
  const sceneRef = useRef(null);
  const buildingGroupRef = useRef(null);
  const cameraRef = useRef(null);
  const controlsRef = useRef(null);
  const lastHouseTypeRef = useRef(null);

  const [wireframe, setWireframe] = useState(false);
  const [showUtilities, setShowUtilities] = useState(true);
  const [showRooms, setShowRooms] = useState(true);
  const [showInteriorWalls, setShowInteriorWalls] = useState(true);
  const [autoRotate, setAutoRotate] = useState(false);
  const [visibleFloors, setVisibleFloors] = useState(99);

  // Wall & Colour customization state
  const [wallStyle, setWallStyle] = useState("solid_stucco");
  const [wallColor, setWallColor] = useState("#f5e6d3");
  const [roofColorHex, setRoofColorHex] = useState("#475569");
  const [accentColorHex, setAccentColorHex] = useState("#0284c7");
  const [interiorWallColor, setInteriorWallColor] = useState("#e2e8f0");
  const [wallOpacity, setWallOpacity] = useState(0.96);

  const maxFloors = modelData?.building?.floors || 1;
  const effectiveVisibleFloors = Math.min(visibleFloors, maxFloors);

  useEffect(() => {
    setVisibleFloors(maxFloors);
  }, [maxFloors]);

  // Sync palette defaults only when switching building archetype
  useEffect(() => {
    const b = modelData?.building;
    if (!b) return;
    const key = `${b.category}:${b.house_type}`;
    if (lastHouseTypeRef.current !== key) {
      lastHouseTypeRef.current = key;
      if (b.palette) {
        setWallColor(b.palette.facade || "#e2e8f0");
        setRoofColorHex(b.palette.roof || "#475569");
        setAccentColorHex(b.palette.accent || "#0ea5e9");
      }
      if (b.house_type === "office_tower" || b.house_type === "shopping_mall" || b.house_type === "retail_plaza") {
        setWallStyle("glass_curtain");
        setWallOpacity(0.46);
      } else {
        setWallStyle("solid_stucco");
        setWallOpacity(0.96);
      }
    }
  }, [modelData]);

  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x090f1d);
    scene.fog = new THREE.Fog(0x090f1d, 45, 130);

    const width = container.clientWidth || 720;
    const height = container.clientHeight || 480;
    const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 300);
    camera.position.set(24, 18, 26);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    container.innerHTML = "";
    container.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.maxPolarAngle = Math.PI / 2 - 0.03;
    controls.target.set(0, 3, 0);

    scene.add(new THREE.AmbientLight(0xcbd5e1, 0.8));
    const hemi = new THREE.HemisphereLight(0xe0f2fe, 0x1e293b, 0.55);
    scene.add(hemi);

    const sun = new THREE.DirectionalLight(0xfffbeb, 1.35);
    sun.position.set(22, 34, 18);
    sun.castShadow = true;
    sun.shadow.mapSize.width = 2048;
    sun.shadow.mapSize.height = 2048;
    sun.shadow.camera.near = 2;
    sun.shadow.camera.far = 110;
    const d = 28;
    sun.shadow.camera.left = -d;
    sun.shadow.camera.right = d;
    sun.shadow.camera.top = d;
    sun.shadow.camera.bottom = -d;
    scene.add(sun);

    const grid = new THREE.GridHelper(90, 45, 0x1e293b, 0x162033);
    grid.position.y = -0.05;
    scene.add(grid);

    const buildingGroup = new THREE.Group();
    scene.add(buildingGroup);

    sceneRef.current = scene;
    buildingGroupRef.current = buildingGroup;
    cameraRef.current = camera;
    controlsRef.current = controls;

    const handleResize = () => {
      if (!container) return;
      const w = container.clientWidth || 720;
      const h = container.clientHeight || 480;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };
    window.addEventListener("resize", handleResize);

    let frameId = 0;
    const animate = () => {
      frameId = requestAnimationFrame(animate);
      controls.update();
      renderer.render(scene, camera);
    };
    animate();

    return () => {
      cancelAnimationFrame(frameId);
      window.removeEventListener("resize", handleResize);
      controls.dispose();
      renderer.dispose();
    };
  }, []);

  useEffect(() => {
    if (controlsRef.current) {
      controlsRef.current.autoRotate = autoRotate;
      controlsRef.current.autoRotateSpeed = 1.2;
    }
  }, [autoRotate]);

  useEffect(() => {
    const group = buildingGroupRef.current;
    if (!group || !modelData) return;
    clearGroup(group);

    const { plot, building, utilities } = modelData;
    const plotW = plot.width_m;
    const plotD = plot.depth_m;

    // 1. Site Plot Terrain Pad
    const groundGeo = new THREE.BoxGeometry(plotW, 0.25, plotD);
    const groundMat = new THREE.MeshStandardMaterial({
      color: 0x1f3a2e,
      roughness: 0.9,
      transparent: showUtilities,
      opacity: showUtilities ? 0.58 : 1.0,
    });
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.position.y = -0.125;
    ground.receiveShadow = true;
    group.add(ground);

    const borderGeo = new THREE.EdgesGeometry(new THREE.BoxGeometry(plotW, 0.06, plotD));
    const borderLine = new THREE.LineSegments(
      borderGeo,
      new THREE.LineBasicMaterial({ color: 0xf59e0b })
    );
    borderLine.position.y = 0.03;
    group.add(borderLine);

    // Front Road Strip (+Z side)
    const roadW = Math.min(12, Math.max(4, plot.road_width_m || 9));
    const roadMesh = new THREE.Mesh(
      new THREE.BoxGeometry(plotW + 10, 0.14, roadW),
      new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.95 })
    );
    roadMesh.position.set(0, -0.07, plotD / 2 + roadW / 2 + 0.4);
    roadMesh.receiveShadow = true;
    group.add(roadMesh);

    for (let x = -plotW / 2 - 3; x <= plotW / 2 + 3; x += 3.2) {
      const dash = new THREE.Mesh(
        new THREE.BoxGeometry(1.5, 0.02, 0.16),
        new THREE.MeshBasicMaterial({ color: 0xfacc15 })
      );
      dash.position.set(x, 0.01, plotD / 2 + roadW / 2 + 0.4);
      group.add(dash);
    }

    // 2. Underground Utilities
    if (showUtilities && utilities) {
      const pipeSpecs = [
        { points: utilities.storm_drain, color: 0x38bdf8, radius: 0.14 },
        { points: utilities.water_supply, color: 0x22c55e, radius: 0.10 },
        { points: utilities.sewer_line, color: 0xf97316, radius: 0.12 },
      ];
      pipeSpecs.forEach(({ points, color, radius }) => {
        if (!points || points.length < 2) return;
        const vectors = points.map((p) => new THREE.Vector3(p[0], p[1], p[2]));
        const curve = new THREE.CatmullRomCurve3(vectors);
        const tubeGeo = new THREE.TubeGeometry(curve, 24, radius, 8, false);
        const tubeMat = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.25 });
        group.add(new THREE.Mesh(tubeGeo, tubeMat));
      });
    }

    // 3. Building Geometry + Custom Walls & Colours
    const bW = building.width_m;
    const bD = building.depth_m;
    const cx = building.center_x || 0;
    const cz = building.center_z || 0;
    const fh = building.floor_height_m;
    const colSize = building.column_size_m || 0.38;
    const roofStyle = building.roof_style || "flat";
    const roofHeight = building.roof_height_m || 0.9;
    const balconyDepth = building.balcony_depth_m || 0;
    const porchDepth = building.porch_depth_m || 0;
    const courtyard = building.courtyard || null;

    const styleSpec = WALL_STYLE_OPTIONS.find((s) => s.id === wallStyle) || WALL_STYLE_OPTIONS[0];
    const facadeColor = new THREE.Color(wallColor);
    const accentColor = new THREE.Color(accentColorHex);
    const roofColor = new THREE.Color(roofColorHex);
    const intWallColor = new THREE.Color(interiorWallColor);
    const isTransparentWall = wallOpacity < 0.95 || wallStyle === "glass_curtain" || wallStyle === "xray_rooms";

    // Plinth / Foundation Pad
    const plinth = new THREE.Mesh(
      new THREE.BoxGeometry(bW + 0.6, 0.45, bD + 0.6),
      new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.85, wireframe })
    );
    plinth.position.set(cx, 0.225, cz);
    plinth.castShadow = true;
    plinth.receiveShadow = true;
    group.add(plinth);

    if (courtyard) {
      const isMall = building.house_type === "shopping_mall";
      const garden = new THREE.Mesh(
        new THREE.BoxGeometry(courtyard.width_m * 0.9, 0.48, courtyard.depth_m * 0.9),
        new THREE.MeshStandardMaterial({ color: isMall ? 0xfde68a : 0x16a34a, roughness: 0.85, wireframe })
      );
      garden.position.set(cx, 0.24, cz);
      group.add(garden);
    }

    // Front Porch / Canopy (+Z side)
    if (porchDepth > 0) {
      const porchW = Math.min(bW * 0.65, 6.5);
      const porchDeck = new THREE.Mesh(
        new THREE.BoxGeometry(porchW, 0.35, porchDepth),
        new THREE.MeshStandardMaterial({ color: 0x78716c, roughness: 0.85, wireframe })
      );
      porchDeck.position.set(cx, 0.175, cz + bD / 2 + porchDepth / 2 + 0.25);
      porchDeck.receiveShadow = true;
      group.add(porchDeck);

      const porchRoof = new THREE.Mesh(
        new THREE.BoxGeometry(porchW + 0.3, 0.16, porchDepth + 0.3),
        new THREE.MeshStandardMaterial({ color: roofColor, roughness: 0.6, wireframe })
      );
      porchRoof.position.set(cx, 0.45 + fh - 0.1, cz + bD / 2 + porchDepth / 2 + 0.2);
      porchRoof.castShadow = true;
      group.add(porchRoof);

      [-porchW / 2 + 0.25, porchW / 2 - 0.25].forEach((px) => {
        const post = new THREE.Mesh(
          new THREE.BoxGeometry(0.22, fh - 0.2, 0.22),
          new THREE.MeshStandardMaterial({ color: facadeColor, roughness: 0.6, wireframe })
        );
        post.position.set(cx + px, 0.45 + (fh - 0.2) / 2, cz + bD / 2 + porchDepth + 0.05);
        post.castShadow = true;
        group.add(post);
      });
    }

    const floorPlans = building.floor_plans || [];
    const floorsToRender = Math.min(effectiveVisibleFloors, building.floors);

    const extWallMat = new THREE.MeshStandardMaterial({
      color: facadeColor,
      transparent: isTransparentWall,
      opacity: wallOpacity,
      roughness: styleSpec.roughness,
      metalness: styleSpec.metalness,
      wireframe,
    });

    const glassMat = new THREE.MeshStandardMaterial({
      color: 0x38bdf8,
      transparent: true,
      opacity: 0.55,
      metalness: 0.65,
      roughness: 0.12,
      wireframe,
    });

    const trimMat = new THREE.MeshStandardMaterial({
      color: accentColor,
      roughness: 0.45,
      metalness: 0.25,
      wireframe,
    });

    const intWallMat = new THREE.MeshStandardMaterial({
      color: intWallColor,
      roughness: 0.78,
      wireframe,
    });

    for (let f = 0; f < floorsToRender; f++) {
      const yBase = 0.45 + f * fh;
      const isStilt = f === 0 && building.parking_stilt;

      // Floor Slab
      const slabMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.7, wireframe });
      if (courtyard) {
        const sideW = (bW - courtyard.width_m) / 2;
        const sideD = (bD - courtyard.depth_m) / 2;
        const slabPieces = [
          { w: bW, d: sideD, x: cx, z: cz + bD / 2 - sideD / 2 },
          { w: bW, d: sideD, x: cx, z: cz - bD / 2 + sideD / 2 },
          { w: sideW, d: courtyard.depth_m, x: cx - bW / 2 + sideW / 2, z: cz },
          { w: sideW, d: courtyard.depth_m, x: cx + bW / 2 - sideW / 2, z: cz },
        ];
        slabPieces.forEach((sp) => {
          const piece = new THREE.Mesh(new THREE.BoxGeometry(sp.w, 0.22, sp.d), slabMat);
          piece.position.set(sp.x, yBase + fh - 0.11, sp.z);
          piece.castShadow = true;
          piece.receiveShadow = true;
          group.add(piece);
        });
      } else {
        const slab = new THREE.Mesh(new THREE.BoxGeometry(bW, 0.22, bD), slabMat);
        slab.position.set(cx, yBase + fh - 0.11, cz);
        slab.castShadow = true;
        slab.receiveShadow = true;
        group.add(slab);
      }

      // Structural Columns
      (building.columns || []).forEach((col) => {
        const colMesh = new THREE.Mesh(
          new THREE.BoxGeometry(colSize, fh, colSize),
          new THREE.MeshStandardMaterial({ color: 0xcbd5e1, roughness: 0.6, wireframe })
        );
        colMesh.position.set(col.x, yBase + fh / 2, col.z);
        colMesh.castShadow = true;
        group.add(colMesh);
      });

      // Stair / Lift Core
      if (building.stair_core && building.house_type !== "courtyard_house" && building.floors > 1) {
        const sc = building.stair_core;
        const coreMesh = new THREE.Mesh(
          new THREE.BoxGeometry(sc.width, fh - 0.1, sc.depth),
          new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.75, wireframe })
        );
        coreMesh.position.set(sc.x, yBase + fh / 2, sc.z);
        coreMesh.castShadow = true;
        group.add(coreMesh);
      }

      if (!isStilt) {
        const fp = floorPlans[f];
        const wallH = fh - 0.24;
        const wallThick = 0.22;

        // Room Zones + Interior Partition Walls
        if (fp && fp.rooms) {
          fp.rooms.forEach((rm) => {
            if (showRooms) {
              const roomH = fh - 0.34;
              const rmMesh = new THREE.Mesh(
                new THREE.BoxGeometry(rm.width * 0.92, roomH, rm.depth * 0.92),
                new THREE.MeshStandardMaterial({
                  color: ROOM_COLORS[rm.type] || 0x38bdf8,
                  transparent: true,
                  opacity: wireframe ? 0.45 : 0.38,
                  roughness: 0.4,
                  wireframe,
                })
              );
              rmMesh.position.set(cx + rm.x, yBase + roomH / 2 + 0.05, cz + rm.z);
              group.add(rmMesh);
            }

            if (showInteriorWalls) {
              const iwH = fh - 0.28;
              const iwT = 0.12;
              const rx = cx + rm.x;
              const rz = cz + rm.z;
              // Draw 2 inner partition edges per room to create crisp room dividers without z-fighting
              const p1 = new THREE.Mesh(new THREE.BoxGeometry(rm.width, iwH, iwT), intWallMat);
              p1.position.set(rx, yBase + iwH / 2, rz);
              // Offset partition walls cleanly along room perimeter
              const pN = new THREE.Mesh(new THREE.BoxGeometry(rm.width * 0.95, iwH, iwT), intWallMat);
              pN.position.set(rx, yBase + iwH / 2, rz - rm.depth / 2);
              const pW = new THREE.Mesh(new THREE.BoxGeometry(iwT, iwH, rm.depth * 0.95), intWallMat);
              pW.position.set(rx - rm.width / 2, yBase + iwH / 2, rz);
              p1.visible = false;
              group.add(pN, pW);
            }
          });
        }

        // Exterior Walls (4 perimeter walls for normal buildings, 4 wings for courtyard)
        if (courtyard) {
          const wingW = (bW - courtyard.width_m) / 2;
          const wingD = (bD - courtyard.depth_m) / 2;
          const wings = [
            { w: bW - 0.06, d: wingD, x: cx, z: cz + bD / 2 - wingD / 2 },
            { w: bW - 0.06, d: wingD, x: cx, z: cz - bD / 2 + wingD / 2 },
            { w: wingW, d: courtyard.depth_m, x: cx - bW / 2 + wingW / 2, z: cz },
            { w: wingW, d: courtyard.depth_m, x: cx + bW / 2 - wingW / 2, z: cz },
          ];
          wings.forEach((wg) => {
            const wMesh = new THREE.Mesh(new THREE.BoxGeometry(wg.w, wallH, wg.d), extWallMat);
            wMesh.position.set(wg.x, yBase + wallH / 2, wg.z);
            wMesh.castShadow = !isTransparentWall;
            group.add(wMesh);
          });
        } else {
          // Front, Back, Left, Right exterior walls
          const wFront = new THREE.Mesh(new THREE.BoxGeometry(bW, wallH, wallThick), extWallMat);
          wFront.position.set(cx, yBase + wallH / 2, cz + bD / 2 - wallThick / 2);
          const wBack = new THREE.Mesh(new THREE.BoxGeometry(bW, wallH, wallThick), extWallMat);
          wBack.position.set(cx, yBase + wallH / 2, cz - bD / 2 + wallThick / 2);
          const wLeft = new THREE.Mesh(new THREE.BoxGeometry(wallThick, wallH, bD), extWallMat);
          wLeft.position.set(cx - bW / 2 + wallThick / 2, yBase + wallH / 2, cz);
          const wRight = new THREE.Mesh(new THREE.BoxGeometry(wallThick, wallH, bD), extWallMat);
          wRight.position.set(cx + bW / 2 - wallThick / 2, yBase + wallH / 2, cz);

          [wFront, wBack, wLeft, wRight].forEach((wm) => {
            wm.castShadow = !isTransparentWall;
            wm.receiveShadow = true;
            group.add(wm);
          });
        }

        // Architectural Windows & Frames on Front & Back Walls
        const winCount = Math.max(2, Math.floor((bW - 2.0) / 3.2));
        const winSpacing = bW / (winCount + 1);
        for (let wi = 1; wi <= winCount; wi++) {
          const wx = cx - bW / 2 + wi * winSpacing;
          // Skip center window on ground floor for front main door
          const isDoorSpot = f === 0 && !isStilt && wi === Math.ceil(winCount / 2);
          if (!isDoorSpot) {
            const winFront = new THREE.Mesh(new THREE.BoxGeometry(1.5, wallH * 0.48, 0.08), glassMat);
            winFront.position.set(wx, yBase + wallH * 0.56, cz + bD / 2 + 0.02);
            const sillFront = new THREE.Mesh(new THREE.BoxGeometry(1.66, 0.09, 0.16), trimMat);
            sillFront.position.set(wx, yBase + wallH * 0.30, cz + bD / 2 + 0.04);
            group.add(winFront, sillFront);
          }

          const winBack = new THREE.Mesh(new THREE.BoxGeometry(1.5, wallH * 0.48, 0.08), glassMat);
          winBack.position.set(wx, yBase + wallH * 0.56, cz - bD / 2 - 0.02);
          group.add(winBack);
        }

        // Side Windows
        const sideWinCount = Math.max(2, Math.floor((bD - 2.0) / 3.8));
        const sideWinSpacing = bD / (sideWinCount + 1);
        for (let si = 1; si <= sideWinCount; si++) {
          const wz = cz - bD / 2 + si * sideWinSpacing;
          const wL = new THREE.Mesh(new THREE.BoxGeometry(0.08, wallH * 0.46, 1.4), glassMat);
          wL.position.set(cx - bW / 2 - 0.02, yBase + wallH * 0.56, wz);
          const wR = wL.clone();
          wR.position.x = cx + bW / 2 + 0.02;
          group.add(wL, wR);
        }

        // Front Entrance Door (Ground Living Floor)
        if (f === 0 && !isStilt) {
          const doorW = building.house_type === "shopping_mall" ? 3.2 : 1.5;
          const doorH = wallH * 0.78;
          const doorMesh = new THREE.Mesh(new THREE.BoxGeometry(doorW, doorH, 0.14), trimMat);
          doorMesh.position.set(cx, yBase + doorH / 2, cz + bD / 2 + 0.03);
          group.add(doorMesh);
        }

        // Vertical Mullions for Glass Curtain Wall or Brick Pilasters
        if (wallStyle === "glass_curtain" || wallStyle === "brick_masonry") {
          const ribCount = Math.max(3, Math.floor(bW / 3.0));
          for (let ri = 0; ri <= ribCount; ri++) {
            const rx = cx - bW / 2 + (bW * ri) / ribCount;
            const rib = new THREE.Mesh(
              new THREE.BoxGeometry(wallStyle === "brick_masonry" ? 0.28 : 0.10, wallH, 0.12),
              trimMat
            );
            rib.position.set(rx, yBase + wallH / 2, cz + bD / 2 + 0.03);
            group.add(rib);
          }
        }

        // Upper-Floor Cantilevered Front Balconies
        if (balconyDepth > 0 && f >= 1) {
          const balcW = Math.min(bW * 0.72, bW - 1.0);
          const balcSlab = new THREE.Mesh(
            new THREE.BoxGeometry(balcW, 0.14, balconyDepth),
            new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.6, wireframe })
          );
          balcSlab.position.set(cx, yBase + 0.07, cz + bD / 2 + balconyDepth / 2);
          balcSlab.castShadow = true;
          group.add(balcSlab);

          const rail = new THREE.Mesh(
            new THREE.BoxGeometry(balcW, 0.95, 0.08),
            new THREE.MeshStandardMaterial({
              color: accentColor,
              transparent: true,
              opacity: 0.65,
              wireframe,
            })
          );
          rail.position.set(cx, yBase + 0.55, cz + bD / 2 + balconyDepth - 0.04);
          group.add(rail);
        }

        // Floor Slab Trim Band
        const band = new THREE.Mesh(
          new THREE.BoxGeometry(bW + 0.22, 0.16, bD + 0.22),
          trimMat
        );
        band.position.set(cx, yBase + fh - 0.08, cz);
        group.add(band);
      }
    }

    // 4. Roof, Solar PV & Rainwater Tank
    if (floorsToRender === building.floors) {
      const roofY = 0.45 + building.floors * fh;

      if (roofStyle === "gable") {
        const overhang = 0.55;
        const halfSpan = bW / 2 + overhang;
        const roofShape = new THREE.Shape();
        roofShape.moveTo(-halfSpan, 0);
        roofShape.lineTo(0, roofHeight);
        roofShape.lineTo(halfSpan, 0);
        roofShape.closePath();

        const extrudeGeo = new THREE.ExtrudeGeometry(roofShape, {
          depth: bD + overhang * 2,
          bevelEnabled: false,
        });
        const gableMesh = new THREE.Mesh(
          extrudeGeo,
          new THREE.MeshStandardMaterial({ color: roofColor, roughness: 0.65, wireframe })
        );
        gableMesh.position.set(cx, roofY, cz - (bD + overhang * 2) / 2);
        gableMesh.castShadow = true;
        gableMesh.receiveShadow = true;
        group.add(gableMesh);
      } else {
        const parapetH = 0.9;
        const parapetMat = new THREE.MeshStandardMaterial({ color: roofColor, wireframe });

        const pN = new THREE.Mesh(new THREE.BoxGeometry(bW, parapetH, 0.18), parapetMat);
        pN.position.set(cx, roofY + parapetH / 2, cz - bD / 2 + 0.09);
        const pS = pN.clone();
        pS.position.z = cz + bD / 2 - 0.09;
        const pW = new THREE.Mesh(new THREE.BoxGeometry(0.18, parapetH, bD), parapetMat);
        pW.position.set(cx - bW / 2 + 0.09, roofY + parapetH / 2, cz);
        const pE = pW.clone();
        pE.position.x = cx + bW / 2 - 0.09;
        group.add(pN, pS, pW, pE);

        if (roofStyle === "atrium_skylight" && courtyard) {
          const skylight = new THREE.Mesh(
            new THREE.BoxGeometry(courtyard.width_m + 0.6, 1.1, courtyard.depth_m + 0.6),
            new THREE.MeshStandardMaterial({
              color: 0x7dd3fc,
              transparent: true,
              opacity: 0.48,
              metalness: 0.35,
              roughness: 0.15,
              wireframe,
            })
          );
          skylight.position.set(cx, roofY + 0.55, cz);
          group.add(skylight);
        }
      }

      if (building.include_solar) {
        const panelMat = new THREE.MeshStandardMaterial({
          color: 0x1d4ed8,
          metalness: 0.6,
          roughness: 0.2,
          wireframe,
        });
        const cols = Math.max(2, Math.floor((bW - 2) / 2.2));
        const solarY = roofStyle === "gable" ? roofY + roofHeight * 0.55 : roofY + 0.45;
        for (let i = 0; i < cols; i++) {
          const panel = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.08, Math.min(2.6, bD * 0.35)), panelMat);
          panel.position.set(cx - (cols - 1) * 1.0 + i * 2.0, solarY, cz - bD * 0.15);
          panel.rotation.x = 0.28;
          panel.castShadow = true;
          group.add(panel);
        }
      }

      if (building.include_rainwater) {
        const tank = new THREE.Mesh(
          new THREE.CylinderGeometry(0.85, 0.85, 1.8, 18),
          new THREE.MeshStandardMaterial({ color: 0x0284c7, roughness: 0.4, wireframe })
        );
        tank.position.set(cx + bW * 0.28, roofY + 0.9, cz + bD * 0.24);
        tank.castShadow = true;
        group.add(tank);
      }
    }
  }, [
    modelData,
    wireframe,
    showUtilities,
    showRooms,
    showInteriorWalls,
    effectiveVisibleFloors,
    wallStyle,
    wallColor,
    roofColorHex,
    accentColorHex,
    interiorWallColor,
    wallOpacity,
  ]);

  const resetCamera = () => {
    if (!cameraRef.current || !controlsRef.current) return;
    cameraRef.current.position.set(24, 18, 26);
    controlsRef.current.target.set(0, 3, 0);
    controlsRef.current.update();
  };

  return html`
    <div className="flex flex-col h-full gap-2">
      <!-- Viewport Toolbar -->
      <div className="flex flex-wrap items-center justify-between gap-2 bg-slate-900/80 border border-slate-800 rounded-xl px-3 py-2">
        <div className="flex flex-wrap items-center gap-1.5 text-xs">
          <button
            onClick=${() => setShowInteriorWalls(!showInteriorWalls)}
            className=${`px-2.5 py-1 rounded-lg border ${showInteriorWalls ? "bg-teal-500/20 border-teal-400 text-teal-200" : "bg-slate-800 border-slate-700 text-slate-300"}`}
          >
            Interior Walls: ${showInteriorWalls ? "On" : "Off"}
          </button>
          <button
            onClick=${() => setShowRooms(!showRooms)}
            className=${`px-2.5 py-1 rounded-lg border ${showRooms ? "bg-sky-500/20 border-sky-400 text-sky-200" : "bg-slate-800 border-slate-700 text-slate-300"}`}
          >
            Room Zones: ${showRooms ? "On" : "Off"}
          </button>
          <button
            onClick=${() => setShowUtilities(!showUtilities)}
            className=${`px-2.5 py-1 rounded-lg border ${showUtilities ? "bg-emerald-500/20 border-emerald-400 text-emerald-200" : "bg-slate-800 border-slate-700 text-slate-300"}`}
          >
            Pipes: ${showUtilities ? "On" : "Off"}
          </button>
          <button
            onClick=${() => setWireframe(!wireframe)}
            className=${`px-2.5 py-1 rounded-lg border ${wireframe ? "bg-amber-500/20 border-amber-400 text-amber-200" : "bg-slate-800 border-slate-700 text-slate-300"}`}
          >
            Wireframe
          </button>
          <button
            onClick=${() => setAutoRotate(!autoRotate)}
            className=${`px-2.5 py-1 rounded-lg border ${autoRotate ? "bg-indigo-500/20 border-indigo-400 text-indigo-200" : "bg-slate-800 border-slate-700 text-slate-300"}`}
          >
            ${autoRotate ? "Stop Spin" : "Auto-Rotate"}
          </button>
          <button
            onClick=${resetCamera}
            className="px-2.5 py-1 rounded-lg border bg-slate-800 border-slate-700 text-slate-200 hover:bg-slate-700"
          >
            Reset View
          </button>
        </div>

        <div className="flex items-center gap-2 text-xs text-slate-300">
          <span>Floor Cutaway:</span>
          <input
            type="range"
            min="1"
            max=${maxFloors}
            value=${effectiveVisibleFloors}
            onChange=${(e) => setVisibleFloors(Number(e.target.value))}
            className="w-24 accent-sky-400"
          />
          <span className="font-mono text-sky-300">${effectiveVisibleFloors}/${maxFloors}</span>
        </div>
      </div>

      <!-- Walls & Colours Studio Bar -->
      <div className="bg-slate-900/80 border border-slate-800 rounded-xl px-3 py-2 flex flex-wrap items-center gap-3 text-xs">
        <div className="flex items-center gap-1.5">
          <span className="text-slate-400 font-medium">Wall Style:</span>
          <select
            value=${wallStyle}
            onChange=${(e) => {
              const next = WALL_STYLE_OPTIONS.find((s) => s.id === e.target.value);
              setWallStyle(e.target.value);
              if (next) setWallOpacity(next.opacity);
            }}
            className="bg-slate-950 border border-slate-700 rounded-lg px-2 py-1 text-slate-100"
          >
            ${WALL_STYLE_OPTIONS.map((opt) => html`<option key=${opt.id} value=${opt.id}>${opt.label}</option>`)}
          </select>
        </div>

        <div className="flex items-center gap-1.5">
          <span className="text-slate-400">Wall:</span>
          <input
            type="color"
            value=${wallColor}
            onChange=${(e) => setWallColor(e.target.value)}
            title="Custom Exterior Wall Colour"
            className="w-6 h-6 rounded cursor-pointer bg-transparent border-0"
          />
          <div className="flex gap-1">
            ${WALL_SWATCHES.map((sw) => html`
              <button
                type="button"
                key=${sw.hex}
                title=${sw.name}
                onClick=${() => setWallColor(sw.hex)}
                className=${`w-4 h-4 rounded-full border ${wallColor.toLowerCase() === sw.hex ? "border-white scale-110" : "border-slate-600"}`}
                style=${{ backgroundColor: sw.hex }}
              />
            `)}
          </div>
        </div>

        <div className="flex items-center gap-1.5">
          <span className="text-slate-400">Roof:</span>
          <input
            type="color"
            value=${roofColorHex}
            onChange=${(e) => setRoofColorHex(e.target.value)}
            title="Roof / Parapet Colour"
            className="w-6 h-6 rounded cursor-pointer bg-transparent border-0"
          />
          <div className="flex gap-1">
            ${ROOF_SWATCHES.map((sw) => html`
              <button
                type="button"
                key=${sw.hex}
                title=${sw.name}
                onClick=${() => setRoofColorHex(sw.hex)}
                className=${`w-4 h-4 rounded-full border ${roofColorHex.toLowerCase() === sw.hex ? "border-white scale-110" : "border-slate-600"}`}
                style=${{ backgroundColor: sw.hex }}
              />
            `)}
          </div>
        </div>

        <div className="flex items-center gap-1.5">
          <span className="text-slate-400">Trim/Door:</span>
          <input
            type="color"
            value=${accentColorHex}
            onChange=${(e) => setAccentColorHex(e.target.value)}
            title="Trim, Railings & Door Colour"
            className="w-6 h-6 rounded cursor-pointer bg-transparent border-0"
          />
          <div className="flex gap-1">
            ${ACCENT_SWATCHES.map((sw) => html`
              <button
                type="button"
                key=${sw.hex}
                title=${sw.name}
                onClick=${() => setAccentColorHex(sw.hex)}
                className=${`w-4 h-4 rounded-full border ${accentColorHex.toLowerCase() === sw.hex ? "border-white scale-110" : "border-slate-600"}`}
                style=${{ backgroundColor: sw.hex }}
              />
            `)}
          </div>
        </div>

        <div className="flex items-center gap-1.5">
          <span className="text-slate-400">Inner Walls:</span>
          <input
            type="color"
            value=${interiorWallColor}
            onChange=${(e) => setInteriorWallColor(e.target.value)}
            title="Interior Partition Wall Colour"
            className="w-6 h-6 rounded cursor-pointer bg-transparent border-0"
          />
        </div>

        <div className="flex items-center gap-1.5 ml-auto">
          <span className="text-slate-400">Wall Opacity:</span>
          <input
            type="range"
            min="0.15"
            max="1"
            step="0.05"
            value=${wallOpacity}
            onChange=${(e) => setWallOpacity(Number(e.target.value))}
            className="w-20 accent-sky-400"
          />
        </div>
      </div>

      <!-- 3D Viewport -->
      <div className="relative flex-1 min-h-[430px] rounded-xl overflow-hidden border border-slate-800">
        <div ref=${mountRef} className="w-full h-full min-h-[430px]" />
        ${designSummary && html`
          <div className="absolute top-3 left-3 bg-slate-950/85 backdrop-blur border border-slate-700/80 rounded-xl px-3 py-2 text-xs space-y-0.5 pointer-events-none">
            <div className="font-semibold text-white">${designSummary.variant_name}</div>
            <div className="text-slate-300">
              Footprint: ${designSummary.footprint_width_m}m × ${designSummary.footprint_depth_m}m (${designSummary.ground_coverage_pct}% coverage)
            </div>
            <div className="text-sky-300">
              Built-up: ${designSummary.total_builtup_sqm} m² · FAR ${designSummary.far_achieved} · Height ${designSummary.total_height_m}m
            </div>
          </div>
        `}
        <div className="absolute bottom-3 right-3 bg-slate-950/85 backdrop-blur border border-slate-800 rounded-lg px-2.5 py-1.5 text-[11px] text-slate-300 flex gap-3 pointer-events-none">
          <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-sky-400 inline-block"></span>Storm Drain</span>
          <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-emerald-400 inline-block"></span>Water Supply</span>
          <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-orange-400 inline-block"></span>Sewer</span>
        </div>
      </div>
    </div>
  `;
}
