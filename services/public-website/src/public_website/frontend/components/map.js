import { createElement, useEffect, useRef } from "react";

/** @param {HTMLDivElement | null} mapElement */
function setupMap(mapElement) {
  if (typeof L === "undefined") {
    return;
  }
  if (!mapElement) {
    throw new Error("Missing map element");
  }

  mapElement.textContent = "";
  /** @type {import("leaflet").Map} */
  const map = L.map(mapElement).setView([52.09, 5.12], 7);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }).addTo(map);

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
