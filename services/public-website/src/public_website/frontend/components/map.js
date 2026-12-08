import { createElement, useEffect, useRef } from "react";

/** @returns {import("react").ReactElement} */
export function Map() {
  /** @type {import("react").RefObject<HTMLDivElement | null>} */
  const mapElement = useRef(null);

  useEffect(() => {
    if (typeof L === "undefined") {
      return;
    }
    if (!mapElement.current) {
      throw new Error("Missing map element");
    }

    mapElement.current.textContent = "";
    /** @type {import("leaflet").Map} */
    const map = L.map(mapElement.current).setView([52.09, 5.12], 7);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);

    return () => map.remove();
  }, []);

  return createElement(
    "div",
    { id: "map", ref: mapElement },
    "The map requires Leaflet and an internet connection."
  );
}
