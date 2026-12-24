/** Redrawn from the reference image. Replace with the official vector logo when available. */
export const logoParts = {
  a: "M72 190 155 22H200L274 188H230L177 66 116 190Z",
  swoosh: "M25 182C75 140 130 118 184 112L180 99 241 106 199 143 196 128C140 132 80 150 25 182Z",
  words: [
    { text: "ero", x: 266, width: 292, color: "#071b50" },
    { text: "Part", x: 565, width: 358, color: "#075cea" },
    { text: "Hub", x: 938, width: 356, color: "#f47721" },
  ],
};

export function Logo({ light = false, className = "" }: { light?: boolean; className?: string }) {
  const ink = light ? "#fff" : "#071b50";
  return (
    <svg viewBox="15 10 1290 280" role="img" aria-label="AeroPartHub, powering every flight forward" className={className}>
      <path d={logoParts.a} fill={ink} />
      <path d={logoParts.swoosh} fill="#f47721" stroke={light ? "#071b50" : "#fff"} strokeWidth="7" paintOrder="stroke" />
      {logoParts.words.map((w) => (
        <text key={w.text} x={w.x} y="182" fontSize="200" fontWeight="750" textLength={w.width} lengthAdjust="spacingAndGlyphs"
          fill={light && w.text !== "Hub" ? (w.text === "Part" ? "#7fb0ff" : "#fff") : w.color}>{w.text}</text>
      ))}
      <path d="M28 254H120M1202 254H1292" stroke={ink} strokeWidth="6" />
      <text x="148" y="271" fontSize="50" fontWeight="700" textLength="1030" fill={ink}>POWERING EVERY FLIGHT FORWARD</text>
    </svg>
  );
}
