export const basePath = process.env.NEXT_PUBLIC_BASE_PATH ?? "";
export const shopUrl = process.env.NEXT_PUBLIC_SHOP_URL || `${basePath}/shop/`;
export const enquiryEndpoint = process.env.NEXT_PUBLIC_ENQUIRY_ENDPOINT || "";
export const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || "";

export const navLinks = [
  { label: "About", href: "#about" },
  { label: "Power Systems", href: "#power-systems" },
  { label: "Technology", href: "#technology" },
  { label: "Industries", href: "#industries" },
  { label: "Contact", href: "#contact" },
];

export const productAreas = [
  { name: "Power systems", text: "High-capacity batteries and power distribution." },
  { name: "Propulsion", text: "Brushless motors, speed controllers and propellers." },
  { name: "Intelligent hardware", text: "Flight controllers, sensors and telemetry." },
];

export const components = [
  { name: "Drone frame", text: "Carries every load" },
  { name: "Brushless motors", text: "Turn power into thrust" },
  { name: "Propellers", text: "Move the air" },
  { name: "Speed controllers", text: "Meter power to each motor" },
  { name: "Flight controller", text: "Keeps the aircraft stable" },
  { name: "Sensors", text: "Read position and surroundings" },
  { name: "Telemetry modules", text: "Link aircraft and operator" },
  { name: "Power distribution", text: "Feeds every system" },
];

export const assemblySteps = [
  "Frame moves into position",
  "Arms align with the chassis",
  "Motors attach to the arms",
  "Speed controllers connect",
  "Flight controller and power board integrate",
  "Sensors and control hardware mount",
  "Battery settles into its mount",
  "Propellers align with the shafts",
];

export const industries = [
  { id: "agri", name: "Agricultural UAVs", text: "Endurance and lift for spraying, seeding and crop monitoring." },
  { id: "inspect", name: "Industrial inspection", text: "Dependable power for checking lines, towers and plant from the air." },
  { id: "robotics", name: "Robotics and autonomous systems", text: "Batteries, motors and sensing for machines that work on their own." },
  { id: "mapping", name: "Mapping and surveying", text: "Steady flight and accurate positioning over large sites." },
  { id: "research", name: "Research and development", text: "Individual components for prototypes, test rigs and lab work." },
  { id: "logistics", name: "Logistics and automation", text: "Hardware for moving goods across yards, warehouses and routes." },
] as const;

export const opportunities = [
  "OEM component supply",
  "Bulk hardware requirements",
  "Technology partnerships",
  "Enterprise enquiries",
  "Research and engineering requirements",
];

export const productCategories = ["Batteries", "UAV components", "Propulsion systems", "Sensors", "Avionics", "Robotics hardware"];

/** Add confirmed details here; empty lists are not shown. */
export const contactDetails: { label: string; href: string }[] = [];
export const socialLinks: { label: string; href: string }[] = [];
