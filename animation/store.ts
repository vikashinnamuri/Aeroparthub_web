export const stageIds = ["top", "about", "power-systems", "ecosystem", "technology", "flight"] as const;
export type StageId = (typeof stageIds)[number];

/** The span of master progress held while each section is pinned; the gaps are the transitions. */
export const stageRanges: Record<StageId, [number, number]> = {
  top: [0, 0.035],
  about: [0.1, 0.17],
  "power-systems": [0.2, 0.265],
  ecosystem: [0.3, 0.44],
  technology: [0.465, 0.915],
  flight: [0.945, 1],
};

/** Part of the viewport the subject should sit in: centre and size as fractions. */
export type Box = { cx: number; cy: number; w: number; h: number };

export const desktopBoxes: Record<StageId, Box> = {
  top: { cx: 0.73, cy: 0.545, w: 0.44, h: 0.8 },
  about: { cx: 0.27, cy: 0.55, w: 0.4, h: 0.76 },
  "power-systems": { cx: 0.71, cy: 0.56, w: 0.3, h: 0.68 },
  ecosystem: { cx: 0.66, cy: 0.54, w: 0.62, h: 0.84 },
  technology: { cx: 0.66, cy: 0.54, w: 0.62, h: 0.8 },
  flight: { cx: 0.5, cy: 0.67, w: 0.9, h: 0.58 },
};

/**
 * The one piece of shared, mutable state: written by the scroll listener, read by the render loop.
 * Nothing here goes through React, so scrolling never re-renders.
 */
export const story = {
  target: 0,
  p: 0,
  mobile: false,
  boxes: { ...desktopBoxes },
};
