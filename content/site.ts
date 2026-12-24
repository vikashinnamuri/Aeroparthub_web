export const basePath = process.env.NEXT_PUBLIC_BASE_PATH ?? "";
export const asset = (path: string) => `${basePath}${path}`;

const storeUrl = process.env.NEXT_PUBLIC_SHOP_URL || "";
/** The store's front page, or a placeholder page until the address is configured. */
export const shopUrl = storeUrl || asset("/shop/");
export const enquiryEndpoint = process.env.NEXT_PUBLIC_ENQUIRY_ENDPOINT || "";
export const contactEmail = process.env.NEXT_PUBLIC_CONTACT_EMAIL || "";
export const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || "";

/**
 * Category pages inside the store, as paths relative to the store address, e.g. batteries: "/collections/batteries".
 * A category without a path opens the store's front page.
 */
const categoryPaths: Record<string, string> = {};
export const categoryUrl = (id: string) =>
  storeUrl && categoryPaths[id] ? `${storeUrl.replace(/\/$/, "")}${categoryPaths[id]}` : shopUrl;

export const navLinks = [
  { label: "About", href: "#about" },
  { label: "Power Systems", href: "#power-systems" },
  { label: "Technology", href: "#technology" },
  { label: "Industries", href: "#industries" },
  { label: "Contact", href: "#contact" },
];

/** Add confirmed details here; empty lists are not shown. */
export const contactDetails: { label: string; href: string }[] = [];
export const socialLinks: { label: string; href: string }[] = [];
