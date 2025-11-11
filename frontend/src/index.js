import React from "react";
import { createRoot } from "react-dom/client";
import { Admin, Resource } from "react-admin";
import simpleRestProvider from "ra-data-simple-rest";
import Products from "./products";
import Orders from "./orders";

const dataProvider = simpleRestProvider("http://localhost:8000");

function App() {
  return (
    <Admin dataProvider={dataProvider}>
      <Resource name="products" {...Products} />
      <Resource name="orders" {...Orders} />
    </Admin>
  );
}

const root = createRoot(document.getElementById("root"));
root.render(<App />);
