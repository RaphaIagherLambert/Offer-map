export const HOT_LIST_50 = [
  "iPhone 15",
  "Samsung Galaxy S24",
  "Apple AirPods Pro 2ª geração",
  "Smart TV 55 polegadas 4K",
  "Notebook Dell Inspiron 15",
  "PlayStation 5",
  "Xbox Series X",
  "Geladeira Brastemp Frost Free",
  "Fogão 4 bocas Consul",
  "Micro-ondas Electrolux 31 litros",
  "Ar condicionado Split 12000 BTUs",
  "Aspirador de pó vertical",
  "Air Fryer Mondial 4 litros",
  "Cafeteira Nespresso Vertuo",
  "Liquidificador Philips Walita",
  "Panela de pressão elétrica",
  "Fone de ouvido Bluetooth JBL",
  "Caixa de som JBL Flip 6",
  "Kindle 11ª geração",
  "Tablet Samsung Galaxy Tab A9",
  "Apple Watch Series 9",
  "Smartwatch Xiaomi Redmi Watch",
  "Câmera GoPro Hero 12",
  "Impressora multifuncional HP",
  "Roteador Wi-Fi 6 TP-Link",
  "SSD Kingston 1TB",
  "Memória RAM DDR4 16GB",
  "Placa de vídeo RTX 4060",
  "Monitor gamer 27 polegadas 144Hz",
  "Teclado mecânico Logitech",
  "Mouse sem fio Logitech MX Master",
  "Cadeira gamer DT3 Sports",
  "Mesa para escritório",
  "Tênis Nike Air Max",
  "Tênis Adidas Ultraboost",
  "Bicicleta caloi aro 29",
  "Patinete elétrico Xiaomi",
  "Perfume Lancôme La Vie Est Belle",
  "Kit maquiagem Ruby Rose",
  "Secador de cabelo Taiff",
  "Barbeador Philips OneBlade",
  "Relógio Casio G-Shock",
  "Mochila executiva Samsonite",
  "Mala de viagem 23kg",
  "Ventilador de teto",
  "Purificador de ar",
  "Robô aspirador Xiaomi",
  "Cama box casal ortopédica",
  "Colchão Queen molas ensacadas",
  "Jogo de panelas antiaderente Tramontina",
].map((name, index) => ({ rank: index + 1, name }));

export const DEFAULT_STORES = [
  "Mercado Livre",
  "Amazon Brasil",
  "Americanas",
  "Casas Bahia",
  "Magazine Luiza",
];

export const STORES = [
  { id: "magazine_luiza", name: "Magazine Luiza" },
  { id: "mercado_livre", name: "Mercado Livre" },
  { id: "amazon_br", name: "Amazon Brasil" },
  { id: "americanas", name: "Americanas" },
  { id: "casas_bahia", name: "Casas Bahia" },
];

export type DemoOffer = {
  rank: number;
  name: string;
  price: number;
  googleRank: number;
  best: boolean;
};

const FLAGSHIP_OFFERS = [
  { name: "Mercado Livre", price: 1599, googleRank: 1 },
  { name: "Amazon Brasil", price: 1649, googleRank: 3 },
  { name: "Americanas", price: 1699, googleRank: 4 },
  { name: "Casas Bahia", price: 1749, googleRank: 5 },
  { name: "Magazine Luiza", price: 1799, googleRank: 2 },
];

function hashProduct(name: string) {
  let hash = 0;
  for (let i = 0; i < name.length; i += 1) {
    hash = (hash + name.charCodeAt(i) * (i + 1)) % 10000;
  }
  return hash;
}

export function offersForProduct(productName: string): DemoOffer[] {
  if (productName.toLowerCase().includes("airpods pro")) {
    const sorted = [...FLAGSHIP_OFFERS].sort((a, b) => a.price - b.price);
    return sorted.map((offer, index) => ({
      ...offer,
      rank: index + 1,
      best: index === 0,
    }));
  }

  const base = 400 + (hashProduct(productName) % 2600);
  const raw = DEFAULT_STORES.map((store, index) => ({
    name: store,
    price: base + index * 37 + (hashProduct(productName) % 90),
    googleRank: index + 1,
  }));
  raw.sort((a, b) => a.price - b.price);
  return raw.map((offer, index) => ({
    ...offer,
    rank: index + 1,
    best: index === 0,
  }));
}

export function formatBrl(value: number) {
  return `R$ ${value.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}`;
}

export const SUGGESTIONS_DEMO_CATALOG = [
  ...HOT_LIST_50.map((p) => p.name),
  "iPhone 15 Pro Max 256GB",
  "Samsung Galaxy A54 5G",
  "MacBook Air M2 13 polegadas",
  "Smart TV LG 50 polegadas 4K",
  "Console Nintendo Switch OLED",
  "Aspirador robô iRobot Roomba",
  "Kindle Paperwhite 16GB",
  "Perfume Calvin Klein Eternity",
  "Bicicleta ergométrica Movement",
  "Furadeira parafusadeira Makita",
  "Webcam Logitech C920",
  "Power bank 20000mAh Anker",
  "Câmera de segurança Intelbras IP",
  "Ração Golden Special Cães 15kg",
  "Violão nylon Giannini",
  "Google Nest Mini",
  "Churrasqueira a gás portátil",
];

export function demoSuggestProducts(query: string, limit = 10): string[] {
  const needle = query.trim().toLowerCase();
  if (needle.length < 2) return [];

  const found: string[] = [];
  for (const name of SUGGESTIONS_DEMO_CATALOG) {
    if (name.toLowerCase().includes(needle)) found.push(name);
  }
  for (const name of SUGGESTIONS_DEMO_CATALOG) {
    if (found.length >= limit) break;
    const words = name.toLowerCase().split(" ");
    if (words.some((w) => w.startsWith(needle)) && !found.includes(name)) {
      found.push(name);
    }
  }
  return found.slice(0, limit);
}

export async function fetchProductSuggestions(query: string): Promise<string[] | null> {
  if (query.trim().length < 2) return [];
  try {
    const res = await fetch(
      `/api/products/suggestions?q=${encodeURIComponent(query.trim())}&limit=10`,
    );
    if (!res.ok) return null;
    const data = await res.json();
    return data.suggestions as string[];
  } catch {
    return null;
  }
}

export type UserProduct = {
  id: number;
  name: string;
  created_at: string;
  alert?: { max_price: number; currency: string } | null;
};

async function apiFetch(path: string, init?: RequestInit) {
  const res = await fetch(`/api${path}`, init);
  if (!res.ok) throw new Error(`API ${res.status}`);
  return res;
}

export async function checkApiHealth(): Promise<boolean> {
  try {
    const res = await fetch("/api/health");
    return res.ok;
  } catch {
    return false;
  }
}

export async function fetchProducts(): Promise<UserProduct[] | null> {
  try {
    const res = await apiFetch("/products");
    return await res.json();
  } catch {
    return null;
  }
}

export async function createProduct(
  name: string,
  alert?: { max_price: number; currency: string },
): Promise<UserProduct | null> {
  try {
    const res = await apiFetch("/products", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, alert: alert ?? null }),
    });
    return await res.json();
  } catch {
    return null;
  }
}

export async function fetchProductOffers(productId: number): Promise<ApiOffer[] | null> {
  try {
    const res = await apiFetch(`/products/${productId}/offers?location=BR`);
    return await res.json();
  } catch {
    return null;
  }
}

export async function triggerScan(): Promise<boolean> {
  try {
    await apiFetch("/scan", { method: "POST" });
    return true;
  } catch {
    return false;
  }
}

export type ApiOffer = {
  id: number;
  provider: string;
  source_type: string;
  title: string;
  url: string;
  price: number;
  currency: string;
  search_rank: number | null;
};

export async function fetchHotProducts(): Promise<
  { id: number; rank: number; name: string }[] | null
> {
  try {
    const res = await fetch("/api/hot-products");
    if (!res.ok) return null;
    const data = await res.json();
    return data.products.map((p: { id: number; rank: number; name: string }) => ({
      id: p.id,
      rank: p.rank,
      name: p.name,
    }));
  } catch {
    return null;
  }
}

export async function fetchHotOffers(
  hotProductId: number,
): Promise<ApiOffer[] | null> {
  try {
    const res = await fetch(`/api/hot-products/${hotProductId}/offers?location=BR`);
    if (!res.ok) return null;
    return await res.json();
  } catch {
    return null;
  }
}

export function apiOffersToDemo(offers: ApiOffer[]): DemoOffer[] {
  const providerNames: Record<string, string> = {
    mercado_livre: "Mercado Livre",
    amazon_br: "Amazon Brasil",
    americanas: "Americanas",
    casas_bahia: "Casas Bahia",
    magazine_luiza: "Magazine Luiza",
  };
  const sorted = [...offers].sort((a, b) => a.price - b.price);
  return sorted.map((offer, index) => ({
    rank: index + 1,
    name: providerNames[offer.provider] ?? offer.provider,
    price: offer.price,
    googleRank: offer.search_rank ?? index + 1,
    best: index === 0,
  }));
}
