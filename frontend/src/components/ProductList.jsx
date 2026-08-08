import React, { useEffect, useState } from "react";

export default function ProductList() {
  const [products, setProducts] = useState([]);
  const [sku, setSku] = useState("");
  const [name, setName] = useState("");

  async function fetchProducts() {
    try{
      const res = await fetch("http://127.0.0.1:8000/products");
      const data = await res.json();
      setProducts(data);
    }catch(e){ console.error(e); }
  }

  useEffect(() => { fetchProducts(); }, []);

  async function addProduct(e) {
    e.preventDefault();
    await fetch("http://127.0.0.1:8000/products", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sku, name })
    });
    setSku(""); setName("");
    fetchProducts();
  }

  return (
    <div>
      <h3>Products</h3>
      <form onSubmit={addProduct} style={{marginBottom:10}}>
        <input value={sku} onChange={e => setSku(e.target.value)} placeholder="SKU" required />
        <input value={name} onChange={e => setName(e.target.value)} placeholder="Name" required />
        <button type="submit">Add</button>
      </form>
      <ul>
        {products.map(p => <li key={p.id}>{p.sku} — {p.name} ({p.brand || "—"})</li>)}
      </ul>
    </div>
  );
}
