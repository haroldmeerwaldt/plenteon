import { createElement, useState } from "react";

/** @returns {import("react").ReactElement} */
export function Button() {
  const [count, setCount] = useState(0);

  return createElement(
    "button",
    { type: "button", onClick: () => setCount((previous) => previous + 1) },
    `Clicked ${count} times`
  );
}
