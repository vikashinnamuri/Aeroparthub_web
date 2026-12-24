import { asset } from "@/content/site";

/** Server-rendered so it shows at once; the scene moves its bar and dismisses it when the battery is ready. */
export function Loader() {
  return (
    <div className="loader" aria-hidden="true">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={asset("/brand/logo.webp")} alt="" width={220} height={50} />
      <div className="loader-track">
        <div id="loader-bar" />
      </div>
    </div>
  );
}
