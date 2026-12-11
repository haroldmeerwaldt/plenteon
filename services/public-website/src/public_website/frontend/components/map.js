import { createElement, useEffect, useRef } from "react";

/** @param {HTMLDivElement | null} mapElement */
function setupMap(mapElement) {
  // L is Leaflet's global API, provided by the script loaded in index.html.
  if (typeof L === "undefined") {
    return;
  }
  if (!mapElement) {
    throw new Error("Missing map element");
  }

  mapElement.textContent = "";
  /** @type {import("leaflet").Map} */
  const map = L.map(mapElement);
  map.setView([52.09, 5.12], 7);

  /** @type {import("leaflet").TileLayer} */
  const tileLayer = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  });
  tileLayer.addTo(map);

  return () => map.remove();
}

/** @returns {import("react").ReactElement} */
export function Map() {
  /** @type {import("react").RefObject<HTMLDivElement | null>} */
  const mapElement = useRef(null);

  useEffect(() => setupMap(mapElement.current), []);

  return createElement(
    "div",
    { id: "map", ref: mapElement },
    "The map requires Leaflet and an internet connection."
  );
}
