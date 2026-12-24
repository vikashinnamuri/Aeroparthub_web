import { useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { groupSlots } from "@/animation/useStoryScroll";
import { story } from "@/animation/store";
import { callouts } from "@/content/callouts";
import { ecosystem } from "@/content/hardware";
import { rig } from "./rig";

const point = new THREE.Vector3();

type Nodes = { label: HTMLElement; line: SVGLineElement; dot: SVGCircleElement; group: SVGGElement };

/** Keeps the HTML labels and leader lines attached to the projected position of their parts. */
export function Callouts() {
  const nodes = useRef<Map<string, Nodes>>(null);

  useFrame(({ camera, size }) => {
    if (!nodes.current) {
      const found = new Map<string, Nodes>();
      for (const c of callouts) {
        const label = document.querySelector<HTMLElement>(`[data-label="${c.id}"]`);
        const group = document.querySelector<SVGGElement>(`[data-line="${c.id}"]`);
        if (label && group) found.set(c.id, { label, group, line: group.querySelector("line")!, dot: group.querySelector("circle")! });
      }
      if (!found.size) return;
      nodes.current = found;
    }
    const p = story.p;
    const slot = groupSlots.findIndex(([a, b]) => p >= a && p < b - 0.006);
    const active = slot < 0 ? null : ecosystem[slot].id;
    const phone = story.mobile;
    let hoverShown = false;

    for (const c of callouts) {
      const n = nodes.current.get(c.id);
      if (!n) continue;
      const part = rig.parts.get(c.part);
      let show = !!part && ((c.range ? p >= c.range[0] && p <= c.range[1] : false) || (!!c.group && c.group === active));
      // hovering a part shows its own label, one at a time
      if (rig.hovered && c.group) {
        show = c.part === rig.hovered && !hoverShown;
        hoverShown ||= show;
      }
      if (phone && !c.phone) show = false;
      if (show && part) {
        part.updateWorldMatrix(true, false);
        part.localToWorld(point.set(...c.at)).project(camera);
        const x = ((point.x + 1) / 2) * size.width;
        const y = ((1 - point.y) / 2) * size.height;
        const k = phone ? 0.5 : 1;
        const w = n.label.offsetWidth;
        const left = c.dx < 0;
        const edge = 10;
        let lx = x + c.dx * k;
        // keep the whole label on screen
        // once the text column is on the left, labels stay clear of it
        const min = phone ? edge : size.width * (p < 0.29 ? 0.4 : 0.35);
        lx = left ? Math.min(size.width - edge, Math.max(min + w, lx)) : Math.max(min, Math.min(size.width - w - edge, lx));
        const ly = Math.max(96, Math.min(size.height - 40, y + c.dy * k));
        n.label.style.transform = `translate3d(${left ? lx - w : lx}px, ${ly}px, 0) translateY(-50%)`;
        n.line.setAttribute("x1", `${x}`);
        n.line.setAttribute("y1", `${y}`);
        n.line.setAttribute("x2", `${lx}`);
        n.line.setAttribute("y2", `${ly}`);
        n.dot.setAttribute("cx", `${x}`);
        n.dot.setAttribute("cy", `${y}`);
      }
      n.label.classList.toggle("show", show);
      n.group.classList.toggle("show", show);
    }
  });
  return null;
}
