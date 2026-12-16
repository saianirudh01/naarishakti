const API_URL_VARIABLE = "NEXT_PUBLIC_NAARISAKHI_API_URL";

export function getApiBaseUrl(): string {
  const value = process.env.NEXT_PUBLIC_NAARISAKHI_API_URL?.trim();
  if (!value) {
    throw new Error(`${API_URL_VARIABLE} is required. Set it in frontend/.env.local and restart Next.js.`);
  }

  let url: URL;
  try {
    url = new URL(value);
  } catch {
    throw new Error(`${API_URL_VARIABLE} must be an absolute HTTP(S) origin.`);
  }

  if (
    !["http:", "https:"].includes(url.protocol) ||
    url.pathname !== "/" ||
    url.search ||
    url.hash ||
    url.username ||
    url.password
  ) {
    throw new Error(`${API_URL_VARIABLE} must be an HTTP(S) origin without a path, query, or credentials.`);
  }

  if (
    process.env.NODE_ENV === "production" &&
    ["localhost", "127.0.0.1", "::1"].includes(url.hostname)
  ) {
    throw new Error(`${API_URL_VARIABLE} must use the deployed backend origin in production.`);
  }

  return url.origin;
}
