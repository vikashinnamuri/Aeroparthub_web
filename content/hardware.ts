export const productFamilies = [
  { name: "Power Systems", text: "Batteries, cells, chargers and power distribution." },
  { name: "Propulsion", text: "Brushless motors, speed controllers and propellers." },
  { name: "Intelligent Hardware", text: "Flight controllers, sensors, cameras and telemetry." },
];

export const batteryPortfolio = ["High-capacity UAV batteries", "LiPo batteries", "Battery cells", "Charging solutions"];

/** Only what is printed on the supplied battery reference is stated as fact. */
export const batteryFacts = [
  { label: "Capacity", value: "33,000 mAh" },
  { label: "Chemistry", value: "Solid state" },
  { label: "Voltage, size, connector", value: "Ask our team" },
];

export const ecosystem = [
  { id: "airframe", name: "Airframe", parts: "Central chassis, frame plates, arms, mounting structures", text: "The structure every other component is mounted to.", cta: "Explore frames", category: "frames" },
  { id: "propulsion", name: "Propulsion", parts: "Brushless motors, propellers, speed controllers", text: "Precision propulsion components for UAV applications.", cta: "Explore motors", category: "motors" },
  { id: "power", name: "Power", parts: "Battery, power distribution, connectors", text: "Stores energy and delivers it to every system on board.", cta: "Explore batteries", category: "batteries" },
  { id: "control", name: "Control and Intelligence", parts: "Flight controller, GPS, sensors, receiver", text: "Keeps the aircraft stable and aware of where it is.", cta: "Explore controllers", category: "controllers" },
  { id: "imaging", name: "Imaging and Communication", parts: "Cameras, telemetry radio", text: "Carries pictures and data between aircraft and operator.", cta: "Explore cameras", category: "cameras" },
] as const;
export type GroupId = (typeof ecosystem)[number]["id"];

export const assemblyStages = [
  { at: 0.465, name: "Airframe", text: "Plates, arms and landing gear come together." },
  { at: 0.55, name: "Propulsion", text: "Four brushless motors seat on the arms. They turn power into thrust." },
  { at: 0.65, name: "Electronics", text: "Speed controllers, flight controller, sensors and radios take their places." },
  { at: 0.73, name: "Power", text: "The battery turns, settles into its mount and connects." },
  { at: 0.832, name: "Propellers", text: "Four propellers align with the motor shafts." },
  { at: 0.888, name: "Complete", text: "One system, built from individual components." },
];

/** Each photo is a real, CC0 photograph (see docs/ASSETS.md). `focus` keeps its subject in view on narrow screens. */
export const industries = [
  { id: "agriculture", focus: 42, alt: "A dirt track between rows of young orchard trees at dusk", name: "Agriculture", text: "Hardware and power systems for agricultural UAV applications." },
  { id: "inspection", focus: 70, alt: "Boiler equipment, gauges, pipework and a control desk inside a power station", name: "Industrial Inspection", text: "Drone components for inspection and monitoring applications." },
  { id: "robotics", focus: 45, alt: "A machine workshop with an overhead crane and an open roller door", name: "Robotics and Autonomous Systems", text: "Power systems, propulsion and intelligent hardware for autonomous machines." },
  { id: "mapping", focus: 60, alt: "A chalk quarry face under an evening sky", name: "Mapping and Surveying", text: "Hardware components supporting positioning, aerial surveying and mapping applications." },
  { id: "research", focus: 55, alt: "The open test section of a wind tunnel in an aerodynamics laboratory", name: "Research and Development", text: "Components for engineers, institutions, innovators and research teams." },
  { id: "logistics", focus: 45, alt: "A warehouse with stocked racking and a flatbed truck", name: "Logistics and Automation", text: "Hardware technologies for emerging autonomous logistics systems." },
];

export const products = [
  { id: "batteries", name: "Batteries", text: "The flagship range" },
  { id: "motors", name: "Motors", text: "Brushless propulsion" },
  { id: "propellers", name: "Propellers", text: "Matched pairs" },
  { id: "escs", name: "ESCs", text: "Speed control" },
  { id: "controllers", name: "Controllers", text: "Flight control" },
  { id: "sensors", name: "Sensors", text: "Position and range" },
  { id: "avionics", name: "Avionics", text: "Boards and receivers" },
  { id: "chargers", name: "Chargers", text: "Battery charging" },
  { id: "cameras", name: "Cameras", text: "Gimbal imaging" },
  { id: "telemetry", name: "Telemetry", text: "Radio data links" },
];

export const opportunities = [
  "Bulk hardware procurement",
  "OEM requirements",
  "Component supply",
  "Engineering and research requirements",
  "Technology partnerships",
  "Enterprise enquiries",
];
