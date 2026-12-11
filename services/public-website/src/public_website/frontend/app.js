import { createElement } from "react";
import { createRoot } from "react-dom/client";
import { Button } from "./components/button.js";
import { Map } from "./components/map.js";

/**
 * @param {string} id
 * @returns {HTMLElement}
 */
function getRootElement(id) {
  const element = document.getElementById(id);
  if (!element) {
    throw new Error(`Missing root element: ${id}`);
  }
  return element;
}

createRoot(getRootElement("button-root")).render(createElement(Button));
createRoot(getRootElement("map-root")).render(createElement(Map));
