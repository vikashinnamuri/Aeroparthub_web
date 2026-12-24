import * as THREE from "three";
import { logoParts } from "@/components/Logo";

const NAVY = "#071b50", BLUE = "#075cea", ORANGE = "#f47721";
const FONT = '"Inter Variable", sans-serif';

/** Draws the battery's front label. Stretched to fit LABEL in Battery.tsx. */
export function drawLabel(): THREE.CanvasTexture {
  const W = 1100, H = 1760; // drawn tall, shown at LABEL proportions
  const c = document.createElement("canvas");
  c.width = W; c.height = H;
  const g = c.getContext("2d")!;
  g.fillStyle = "#fbfcff";
  g.fillRect(0, 0, W, H);

  /** Text scaled horizontally to an exact width, so the layout does not depend on font metrics. */
  const fit = (text: string, x: number, y: number, size: number, width: number, color: string, weight = 750) => {
    g.save();
    g.font = `${weight} ${size}px ${FONT}`;
    g.fillStyle = color;
    g.translate(x, y);
    g.scale(width / g.measureText(text).width, 1);
    g.fillText(text, 0, 0);
    g.restore();
  };
  const poly = (color: string, ...p: number[]) => {
    g.fillStyle = color;
    g.beginPath();
    for (let i = 0; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]);
    g.fill();
  };

  g.save();
  g.translate(54, 190);
  g.scale(0.76, 0.86);
  g.fillStyle = NAVY;
  g.fill(new Path2D(logoParts.a));
  const swoosh = new Path2D(logoParts.swoosh);
  g.strokeStyle = "#fbfcff"; g.lineWidth = 12; g.stroke(swoosh);
  g.fillStyle = ORANGE; g.fill(swoosh);
  for (const w of logoParts.words) fit(w.text, w.x, 182, 200, w.width, w.color);
  g.restore();

  fit("SOLID STATE BATTERY", 78, 560, 92, 944, NAVY);
  poly(ORANGE, 140, 626, 550, 613, 960, 626, 550, 639);
  fit("33000", 72, 940, 270, 740, NAVY, 800);
  fit("mAh", 838, 936, 100, 190, NAVY);
  poly(BLUE, 0, 1300, W, 950, W, 972, 0, 1510);
  poly(ORANGE, 350, 1388, W, 1000, W, 1130);
  fit("POWERING EVERY FLIGHT FORWARD", 132, 1626, 52, 836, NAVY);
  g.fillStyle = NAVY;
  g.fillRect(56, 1604, 56, 5);
  g.fillRect(988, 1604, 56, 5);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

/** Tileable grey pattern used as a bump map: woven webbing or fine grain. */
export function drawBump(kind: "weave" | "grain"): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const g = c.getContext("2d")!;
  g.fillStyle = "#777";
  g.fillRect(0, 0, 128, 128);
  if (kind === "weave") {
    for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) {
      g.fillStyle = (x + y) % 2 ? "#ddd" : "#333";
      g.fillRect(x * 8, y * 8, 7, 6);
    }
  } else {
    for (let i = 0; i < 5000; i++) {
      const v = Math.floor(Math.random() * 255);
      g.fillStyle = `rgb(${v},${v},${v})`;
      g.fillRect(Math.random() * 128, Math.random() * 128, 1.5, 1.5);
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  return tex;
}
