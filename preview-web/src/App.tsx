import { useCallback, useEffect, useState } from "react";
import {
  DEFAULT_STORES,
  HOT_LIST_50,
  apiOffersToDemo,
  checkApiHealth,
  createProduct,
  demoSuggestProducts,
  fetchHotOffers,
  fetchHotProducts,
  fetchProductOffers,
  fetchProductSuggestions,
  fetchProducts,
  formatBrl,
  offersForProduct,
  triggerScan,
  type DemoOffer,
  type UserProduct,
} from "./data";

type MainTab = "hot" | "mine";

type HotItem = { rank: number; name: string; id?: number };

function OfferPanel({
  productName,
  offers,
  loading,
}: {
  productName: string;
  offers: DemoOffer[];
  loading?: boolean;
}) {
  const best = offers[0];
  const maxPrice = offers.length ? Math.max(...offers.map((o) => o.price)) : 1;

  return (
    <div className="stack">
      <p className="muted">
        Ofertas nas lojas padrão: {DEFAULT_STORES.join(", ")}
        {loading ? " · carregando..." : ""}
      </p>
      <div className="card">
        <div className="card-header">
          <span>{productName}</span>
          {best && <span className="badge success">Melhor preço</span>}
        </div>
        <div className="card-body">
          {best ? (
            <div className="stats">
              <div className="stat">
                <div className="value success">{formatBrl(best.price)}</div>
                <div className="label">Menor preço</div>
              </div>
              <div className="stat">
                <div className="value">{offers.length}</div>
                <div className="label">Ofertas</div>
              </div>
              <div className="stat">
                <div className="value">BR</div>
                <div className="label">Entrega</div>
              </div>
            </div>
          ) : (
            <p className="muted">
              Nenhuma oferta ainda. Clique em &quot;Atualizar ofertas&quot; no topo.
            </p>
          )}
        </div>
      </div>

      {offers.length > 0 && (
        <>
          <div className="bar-chart">
            {offers.map((offer) => (
              <div className="bar-row" key={offer.name}>
                <span>{offer.name}</span>
                <div className="bar-track">
                  <div
                    className="bar-fill"
                    style={{ width: `${(offer.price / maxPrice) * 100}%` }}
                  />
                </div>
                <span>{formatBrl(offer.price)}</span>
              </div>
            ))}
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>#</th>
                  <th>Loja</th>
                  <th>Preço</th>
                  <th>Google</th>
                </tr>
              </thead>
              <tbody>
                {offers.map((offer) => (
                  <tr key={offer.name} className={offer.best ? "best" : ""}>
                    <td>
                      {offer.best ? (
                        <span className="badge success">{offer.rank}</span>
                      ) : (
                        offer.rank
                      )}
                    </td>
                    <td>{offer.name}</td>
                    <td>{formatBrl(offer.price)}</td>
                    <td>#{offer.googleRank}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}

function HotListTab({
  items,
  apiLive,
  onScan,
  scanning,
  scanTick,
}: {
  items: HotItem[];
  apiLive: boolean;
  onScan: () => void;
  scanning: boolean;
  scanTick: number;
}) {
  const [selectedRank, setSelectedRank] = useState(3);
  const selected = items.find((p) => p.rank === selectedRank) ?? items[2];
  const [offers, setOffers] = useState<DemoOffer[]>(() =>
    offersForProduct(selected?.name ?? ""),
  );
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!selected) return;
    async function load() {
      setLoading(true);
      if (apiLive && selected.id) {
        const apiOffers = await fetchHotOffers(selected.id);
        if (apiOffers && apiOffers.length > 0) {
          setOffers(apiOffersToDemo(apiOffers));
          setLoading(false);
          return;
        }
      }
      setOffers(offersForProduct(selected.name));
      setLoading(false);
    }
    load();
  }, [selected, apiLive, scanTick]);

  return (
    <div className="stack">
      <div className="callout">
        <strong>Top 50 — acesso livre</strong>
        Todos os 50 produtos na mesma página. Clique em qualquer item para ver ofertas
        nas lojas padrão.
      </div>
      <div className="row between">
        <h2>Top 50 — Hot List</h2>
        <div className="row">
          <button type="button" className="btn secondary" onClick={onScan} disabled={scanning}>
            {scanning ? "Atualizando..." : "Atualizar ofertas"}
          </button>
          <span className="badge active">Maio 2026</span>
        </div>
      </div>
      <div className="grid-2">
        <div className="card">
          <div className="card-header">
            <span>Ranking completo</span>
            <span className="badge">{items.length} produtos</span>
          </div>
          <div className="hot-scroll">
            <table>
              <thead>
                <tr>
                  <th>#</th>
                  <th>Produto</th>
                </tr>
              </thead>
              <tbody>
                {items.map((product) => (
                  <tr
                    key={product.rank}
                    className={selectedRank === product.rank ? "selected" : ""}
                  >
                    <td>
                      <button
                        type="button"
                        className={`pill ${selectedRank === product.rank ? "active" : ""}`}
                        onClick={() => setSelectedRank(product.rank)}
                      >
                        {product.rank}
                      </button>
                    </td>
                    <td>
                      <button
                        type="button"
                        className={`pill name-pill ${selectedRank === product.rank ? "active" : ""}`}
                        onClick={() => setSelectedRank(product.rank)}
                      >
                        {product.name}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        <div className="stack">
          <h3>{selected.name}</h3>
          <OfferPanel productName={selected.name} offers={offers} loading={loading} />
        </div>
      </div>
    </div>
  );
}

function MyProductsTab({
  onAdd,
  apiLive,
  onScan,
  scanning,
  scanTick,
}: {
  onAdd: () => void;
  apiLive: boolean;
  onScan: () => void;
  scanning: boolean;
  scanTick: number;
}) {
  const [products, setProducts] = useState<UserProduct[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [offers, setOffers] = useState<DemoOffer[]>([]);
  const [loading, setLoading] = useState(false);

  const loadProducts = useCallback(async () => {
    if (apiLive) {
      const list = await fetchProducts();
      if (list) {
        setProducts(list);
        if (list.length && !selectedId) setSelectedId(list[0].id);
        return;
      }
    }
    setProducts([
      {
        id: 1,
        name: "Apple AirPods Pro 2ª geração",
        created_at: new Date().toISOString(),
        alert: { max_price: 1700, currency: "BRL" },
      },
    ]);
    if (!selectedId) setSelectedId(1);
  }, [apiLive, selectedId]);

  useEffect(() => {
    loadProducts();
  }, [loadProducts, scanTick]);

  const selected = products.find((p) => p.id === selectedId) ?? products[0];

  useEffect(() => {
    if (!selected) return;
    async function load() {
      setLoading(true);
      if (apiLive && selected.id) {
        const apiOffers = await fetchProductOffers(selected.id);
        if (apiOffers && apiOffers.length > 0) {
          setOffers(apiOffersToDemo(apiOffers));
          setLoading(false);
          return;
        }
      }
      setOffers(offersForProduct(selected.name));
      setLoading(false);
    }
    load();
  }, [selected, apiLive, scanTick]);

  return (
    <div className="stack">
      <div className="callout">
        <strong>Teste aberto</strong>
        Sem cadastro — adicione produtos direto. Ideal para família e amigos.
      </div>
      <div className="row between">
        <h2>Meus produtos</h2>
        <div className="row">
          <button type="button" className="btn secondary" onClick={onScan} disabled={scanning}>
            Atualizar ofertas
          </button>
          <button type="button" className="btn primary" onClick={onAdd}>
            + Registrar produto
          </button>
        </div>
      </div>
      {products.length === 0 ? (
        <p className="muted">Nenhum produto ainda. Clique em &quot;Registrar produto&quot;.</p>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Produto</th>
                <th>Alerta</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {products.map((p) => (
                <tr key={p.id} className={selectedId === p.id ? "selected" : ""}>
                  <td>{p.name}</td>
                  <td>
                    {p.alert ? (
                      <span className="badge success">
                        ≤ {formatBrl(p.alert.max_price)}
                      </span>
                    ) : (
                      <span className="muted">—</span>
                    )}
                  </td>
                  <td>
                    <button
                      type="button"
                      className="btn ghost"
                      onClick={() => setSelectedId(p.id)}
                    >
                      Ver ofertas
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {selected && (
        <OfferPanel productName={selected.name} offers={offers} loading={loading} />
      )}
    </div>
  );
}

function AddProductModal({
  onClose,
  onSaved,
  apiLive,
}: {
  onClose: () => void;
  onSaved: () => void;
  apiLive: boolean;
}) {
  const [query, setQuery] = useState("");
  const [alertOn, setAlertOn] = useState(false);
  const [maxPrice, setMaxPrice] = useState("1700");
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [loadingSuggestions, setLoadingSuggestions] = useState(false);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    const timer = setTimeout(async () => {
      if (query.trim().length < 2) {
        setSuggestions([]);
        return;
      }
      setLoadingSuggestions(true);
      const live = await fetchProductSuggestions(query);
      setSuggestions(live ?? demoSuggestProducts(query));
      setLoadingSuggestions(false);
    }, 300);
    return () => clearTimeout(timer);
  }, [query]);

  async function handleSave() {
    if (query.trim().length < 2) return;
    setSaving(true);
    const alert =
      alertOn && Number(maxPrice) > 0
        ? { max_price: Number(maxPrice), currency: "BRL" }
        : undefined;

    if (apiLive) {
      const created = await createProduct(query.trim(), alert);
      if (created) {
        await triggerScan();
        onSaved();
        onClose();
      }
    } else {
      onSaved();
      onClose();
    }
    setSaving(false);
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal card" onClick={(e) => e.stopPropagation()}>
        <div className="card-header">
          <span>Registrar produto</span>
          <button type="button" className="btn ghost" onClick={onClose}>
            Fechar
          </button>
        </div>
        <div className="card-body stack">
          <p className="muted">
            Pesquise como no Google. Clique numa sugestão para preencher.
          </p>
          <input
            className="input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ex: iPhone 15 Pro Max"
            autoFocus
          />
          {loadingSuggestions && <p className="muted">Buscando...</p>}
          {!loadingSuggestions && suggestions.length > 0 && (
            <div className="row">
              {suggestions.map((s) => (
                <button key={s} type="button" className="pill" onClick={() => setQuery(s)}>
                  {s}
                </button>
              ))}
            </div>
          )}
          <label className="checkbox-row">
            <input
              type="checkbox"
              checked={alertOn}
              onChange={(e) => setAlertOn(e.target.checked)}
            />
            Alerta de preço (opcional)
          </label>
          {alertOn && (
            <input
              className="input"
              type="number"
              value={maxPrice}
              onChange={(e) => setMaxPrice(e.target.value)}
              placeholder="Preço máximo em BRL"
            />
          )}
          <button
            type="button"
            className="btn primary"
            onClick={handleSave}
            disabled={saving || query.trim().length < 2}
          >
            {saving ? "Salvando..." : "Salvar produto"}
          </button>
        </div>
      </div>
    </div>
  );
}

export default function App() {
  const [tab, setTab] = useState<MainTab>("hot");
  const [hotItems, setHotItems] = useState<HotItem[]>(HOT_LIST_50);
  const [apiLive, setApiLive] = useState(false);
  const [showAdd, setShowAdd] = useState(false);
  const [scanning, setScanning] = useState(false);
  const [scanTick, setScanTick] = useState(0);

  useEffect(() => {
    checkApiHealth().then(setApiLive);
    fetchHotProducts().then((products) => {
      if (products && products.length > 0) setHotItems(products);
    });
  }, []);

  async function handleScan() {
    setScanning(true);
    if (apiLive) await triggerScan();
    setScanTick((t) => t + 1);
    setScanning(false);
  }

  return (
    <div className="app">
      <div className="row">
        <div className="logo">om</div>
        <div className="header-brand">
          <strong>offer-map</strong>
          <div className="subtitle">Comparar ofertas sem viés</div>
        </div>
        <div className="spacer" />
        <span className="badge success">Teste aberto</span>
      </div>

      <div className={`api-banner ${apiLive ? "live" : "demo"}`}>
        {apiLive
          ? "Sistema ativo · sem cadastro necessário"
          : "Modo offline — inicie com run-standalone.bat para dados reais"}
      </div>

      <div className="row">
        <button
          type="button"
          className={`pill ${tab === "hot" ? "active" : ""}`}
          onClick={() => setTab("hot")}
        >
          Top 50 (Hot List)
        </button>
        <button
          type="button"
          className={`pill ${tab === "mine" ? "active" : ""}`}
          onClick={() => setTab("mine")}
        >
          Meus produtos
        </button>
      </div>

      <div className="divider" />

      {tab === "hot" && (
        <HotListTab
          items={hotItems}
          apiLive={apiLive}
          onScan={handleScan}
          scanning={scanning}
          scanTick={scanTick}
        />
      )}
      {tab === "mine" && (
        <MyProductsTab
          onAdd={() => setShowAdd(true)}
          apiLive={apiLive}
          onScan={handleScan}
          scanning={scanning}
          scanTick={scanTick}
        />
      )}

      {showAdd && (
        <AddProductModal
          onClose={() => setShowAdd(false)}
          onSaved={() => setScanTick((t) => t + 1)}
          apiLive={apiLive}
        />
      )}
    </div>
  );
}
