"use client";

import { useEffect, useState } from "react";

export function useQuery() {
  const [query, setQuery] = useState(
    () => new URLSearchParams(window.location.search),
  );

  useEffect(() => {
    const onPopstate = () => {
      setQuery(new URLSearchParams(window.location.search));
    };

    window.addEventListener("popstate", onPopstate);

    // **NEW: listen pushState & replaceState**
    const wrapHistoryMethod = (method: "pushState" | "replaceState") => {
      const original = window.history[method];
      window.history[method] = function (...args: any[]) {
        const result = original.apply(this, args);
        window.dispatchEvent(new Event("locationchange"));
        return result;
      };
    };

    wrapHistoryMethod("pushState");
    wrapHistoryMethod("replaceState");

    const onLocationChange = () => {
      setQuery(new URLSearchParams(window.location.search));
    };

    window.addEventListener("locationchange", onLocationChange);

    return () => {
      window.removeEventListener("popstate", onPopstate);
      window.removeEventListener("locationchange", onLocationChange);
    };
  }, []);

  const setQueryParam = (key: string, value: string) => {
    const params = new URLSearchParams(window.location.search);
    params.set(key, value);
    const newUrl = `${window.location.pathname}?${params.toString()}`;
    window.history.pushState({}, "", newUrl);

    // **NEW: dispatch locationchange supaya re-render**
    window.dispatchEvent(new Event("locationchange"));
  };

  return { query, setQueryParam };
}
