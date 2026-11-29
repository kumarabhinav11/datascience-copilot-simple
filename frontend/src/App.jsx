import { useEffect, useMemo, useState } from "react";

const DEFAULT_FILTERS = {
  q: "",
  category: "all",
  status: "all",
  minPrice: "",
  maxPrice: "",
  inStock: false,
  sort: "-created_at",
};

const EMPTY_FORM = {
  name: "",
  category: "Electronics",
  status: "active",
  price: "",
  stock: "10",
  description: "",
};

function buildQueryString(filters) {
  const params = new URLSearchParams();
  if (filters.q.trim()) params.set("q", filters.q.trim());
  if (filters.category !== "all") params.set("category", filters.category);
  if (filters.status !== "all") params.set("status", filters.status);
  if (filters.minPrice !== "") params.set("min_price", filters.minPrice);
  if (filters.maxPrice !== "") params.set("max_price", filters.maxPrice);
  if (filters.inStock) params.set("in_stock", "true");
  if (filters.sort && filters.sort !== "-created_at") {
    params.set("sort", filters.sort);
  }
  return params.toString();
}

export default function App() {
  const [filters, setFilters] = useState(DEFAULT_FILTERS);
  const [debouncedTextFilters, setDebouncedTextFilters] = useState({
    q: "",
    minPrice: "",
    maxPrice: "",
  });

  const [items, setItems] = useState([]);
  const [categories, setCategories] = useState([]);
  const [counts, setCounts] = useState({ count: 0, total: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshTick, setRefreshTick] = useState(0);

  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState(EMPTY_FORM);
  const [formError, setFormError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedTextFilters({
        q: filters.q,
        minPrice: filters.minPrice,
        maxPrice: filters.maxPrice,
      });
    }, 250);
    return () => clearTimeout(timer);
  }, [filters.q, filters.minPrice, filters.maxPrice]);

  const activeFilters = useMemo(
    () => ({
      ...filters,
      q: debouncedTextFilters.q,
      minPrice: debouncedTextFilters.minPrice,
      maxPrice: debouncedTextFilters.maxPrice,
    }),
    [filters, debouncedTextFilters]
  );

  const queryString = useMemo(
    () => buildQueryString(activeFilters),
    [activeFilters]
  );

  const endpointPath = queryString ? `/api/items/?${queryString}` : "/api/items/";

  useEffect(() => {
    const controller = new AbortController();

    async function fetchItems() {
      setLoading(true);
      setError("");
      try {
        const res = await fetch(endpointPath, { signal: controller.signal });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.error || `Request failed with status ${res.status}`);
        }
        setItems(data.results || []);
        setCategories(data.categories || []);
        setCounts({ count: data.count ?? 0, total: data.total_count ?? 0 });
      } catch (err) {
        if (err.name === "AbortError") return;
        setError(
          err.message ||
            "Could not reach Django API. Make sure the backend server is running on port 8000."
        );
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    fetchItems();
    return () => controller.abort();
  }, [endpointPath, refreshTick]);

  function updateFilter(key, value) {
    setFilters((prev) => ({ ...prev, [key]: value }));
  }

  function resetFilters() {
    setFilters(DEFAULT_FILTERS);
    setDebouncedTextFilters({ q: "", minPrice: "", maxPrice: "" });
  }

  async function handleCreateItem(e) {
    e.preventDefault();
    setFormError("");
    setSubmitting(true);
    try {
      const res = await fetch("/api/items/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ...formData,
          price: Number(formData.price),
          stock: Number(formData.stock || 0),
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || "Failed to create item.");
      }
      setFormData(EMPTY_FORM);
      setShowForm(false);
      setRefreshTick((t) => t + 1);
    } catch (err) {
      setFormError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  async function handleDeleteItem(id) {
    try {
      const res = await fetch(`/api/items/${id}/`, { method: "DELETE" });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.error || "Failed to delete item.");
      }
      setRefreshTick((t) => t + 1);
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="page">
      <header className="header">
        <div>
          <p className="eyebrow">React + Python Django</p>
          <h1>Basic Query Explorer</h1>
          <p className="subtitle">
            Filter, search, sort, and manage SQLite records via a Django ORM REST endpoint.
          </p>
        </div>
        <button
          type="button"
          className="btn btn-primary"
          onClick={() => setShowForm((v) => !v)}
        >
          {showForm ? "Close Form" : "+ Add Item"}
        </button>
      </header>

      {showForm && (
        <form className="card form-card" onSubmit={handleCreateItem}>
          <h2>Add New Item</h2>
          {formError && <div className="alert alert-error">{formError}</div>}
          <div className="form-grid">
            <label>
              Name *
              <input
                required
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                placeholder="e.g. Wireless Mouse"
              />
            </label>
            <label>
              Category *
              <input
                required
                value={formData.category}
                onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                placeholder="e.g. Electronics"
              />
            </label>
            <label>
              Status
              <select
                value={formData.status}
                onChange={(e) => setFormData({ ...formData, status: e.target.value })}
              >
                <option value="active">Active</option>
                <option value="draft">Draft</option>
                <option value="archived">Archived</option>
              </select>
            </label>
            <label>
              Price ($) *
              <input
                required
                type="number"
                min="0"
                step="0.01"
                value={formData.price}
                onChange={(e) => setFormData({ ...formData, price: e.target.value })}
                placeholder="49.99"
              />
            </label>
            <label>
              Stock
              <input
                type="number"
                min="0"
                step="1"
                value={formData.stock}
                onChange={(e) => setFormData({ ...formData, stock: e.target.value })}
              />
            </label>
            <label className="span-2">
              Description
              <input
                value={formData.description}
                onChange={(e) =>
                  setFormData({ ...formData, description: e.target.value })
                }
                placeholder="Short searchable description"
              />
            </label>
          </div>
          <div className="form-actions">
            <button type="submit" className="btn btn-primary" disabled={submitting}>
              {submitting ? "Saving..." : "Save Item"}
            </button>
          </div>
        </form>
      )}

      <section className="card controls-card">
        <div className="controls-grid">
          <label className="search-field">
            Search (`q`)
            <input
              type="search"
              value={filters.q}
              onChange={(e) => updateFilter("q", e.target.value)}
              placeholder="Search name, description, or category..."
            />
          </label>

          <label>
            Category
            <select
              value={filters.category}
              onChange={(e) => updateFilter("category", e.target.value)}
            >
              <option value="all">All categories</option>
              {categories.map((cat) => (
                <option key={cat} value={cat}>
                  {cat}
                </option>
              ))}
            </select>
          </label>

          <label>
            Status
            <select
              value={filters.status}
              onChange={(e) => updateFilter("status", e.target.value)}
            >
              <option value="all">All statuses</option>
              <option value="active">Active</option>
              <option value="draft">Draft</option>
              <option value="archived">Archived</option>
            </select>
          </label>

          <label>
            Min Price
            <input
              type="number"
              min="0"
              step="0.01"
              value={filters.minPrice}
              onChange={(e) => updateFilter("minPrice", e.target.value)}
              placeholder="0"
            />
          </label>

          <label>
            Max Price
            <input
              type="number"
              min="0"
              step="0.01"
              value={filters.maxPrice}
              onChange={(e) => updateFilter("maxPrice", e.target.value)}
              placeholder="500"
            />
          </label>

          <label>
            Sort By
            <select
              value={filters.sort}
              onChange={(e) => updateFilter("sort", e.target.value)}
            >
              <option value="-created_at">Newest first</option>
              <option value="created_at">Oldest first</option>
              <option value="name">Name (A-Z)</option>
              <option value="-name">Name (Z-A)</option>
              <option value="price">Price (low to high)</option>
              <option value="-price">Price (high to low)</option>
              <option value="-stock">Stock (high to low)</option>
            </select>
          </label>
        </div>

        <div className="controls-footer">
          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={filters.inStock}
              onChange={(e) => updateFilter("inStock", e.target.checked)}
            />
            In stock only (`stock &gt; 0`)
          </label>

          <div className="query-meta">
            <code className="query-pill">GET {endpointPath}</code>
            <button type="button" className="btn btn-ghost" onClick={resetFilters}>
              Reset
            </button>
          </div>
        </div>
      </section>

      {error && <div className="alert alert-error">{error}</div>}

      <section className="card results-card">
        <div className="results-header">
          <span>
            Showing <strong>{counts.count}</strong> of <strong>{counts.total}</strong>{" "}
            items
          </span>
          {loading && <span className="muted">Querying Django...</span>}
        </div>

        {!loading && items.length === 0 ? (
          <div className="empty-state">
            No items match your current query. Try clearing some filters or adding a new item.
          </div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Category</th>
                  <th>Status</th>
                  <th className="num">Price</th>
                  <th className="num">Stock</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {items.map((item) => (
                  <tr key={item.id}>
                    <td>
                      <div className="item-name">{item.name}</div>
                      {item.description && (
                        <div className="item-desc">{item.description}</div>
                      )}
                    </td>
                    <td>
                      <span className="tag">{item.category}</span>
                    </td>
                    <td>
                      <span className={`badge badge-${item.status}`}>
                        {item.status}
                      </span>
                    </td>
                    <td className="num">${item.price.toFixed(2)}</td>
                    <td className="num">
                      <span className={item.stock === 0 ? "out-of-stock" : ""}>
                        {item.stock}
                      </span>
                    </td>
                    <td className="num">
                      <button
                        type="button"
                        className="btn-delete"
                        onClick={() => handleDeleteItem(item.id)}
                        title="Delete item"
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
