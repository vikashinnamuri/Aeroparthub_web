import { products } from "@/content/hardware";
import { asset, categoryUrl } from "@/content/site";

export function Products() {
  const [flagship, ...rest] = products;
  const image = (id: string, w: number, h: number) => (
    // eslint-disable-next-line @next/next/no-img-element
    <img src={asset(`/renders/${id}.webp`)} alt="" width={w} height={h} loading="lazy" decoding="async" />
  );
  return (
    <section id="products" aria-labelledby="products-title" className="bg-white px-6 py-20 md:px-[clamp(2.5rem,6vw,7rem)] md:py-32">
      <h2 id="products-title" className="headline max-w-3xl">
        Everything You Need to Build What’s Next.
      </h2>
      <a href={categoryUrl(flagship.id)} className="product product-flagship mt-10 md:mt-14">
        <div>
          <p className="eyebrow text-electric">{flagship.text}</p>
          <h3 className="headline mt-3">{flagship.name}</h3>
          <span className="btn btn-primary mt-6">Explore batteries</span>
        </div>
        {image(flagship.id, 1200, 860)}
      </a>
      <ul className="mt-4 grid grid-cols-2 gap-3 md:mt-5 md:grid-cols-3 md:gap-5">
        {rest.map((p) => (
          <li key={p.id}>
            <a href={categoryUrl(p.id)} className="product">
              {image(p.id, 800, 640)}
              <h3>{p.name}</h3>
              <p>{p.text}</p>
              <span className="link">
                Explore <span aria-hidden="true">→</span>
              </span>
            </a>
          </li>
        ))}
      </ul>
      <p className="mt-6 text-sm text-slate">Images are illustrative renders, not specific products.</p>
    </section>
  );
}
