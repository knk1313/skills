import React from "react";
import { createRoot } from "react-dom/client";
import { buildTree } from "./build-tree.mjs";

const data = window.__CHART_DATA__;
const root = document.getElementById("app");
createRoot(root).render(buildTree(data));
