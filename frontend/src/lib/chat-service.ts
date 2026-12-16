import { API_ENDPOINTS, API_REQUEST_TIMEOUT_MS } from "@/constants/api";
import { getApiBaseUrl } from "@/config/env";
import { getPromptIcon } from "@/data/prompts";
import type { ChatResponse, Citation, Prompt, PromptId } from "@/types/chat";

type ApiErrorPayload = {
  error?: {
    code?: unknown;
    message?: unknown;
  };
};

type PromptCatalogPayload = {
  prompts?: unknown;
};

type RawChatResponse = {
  status?: unknown;
  paragraphs?: unknown;
  bullets?: unknown;
  citations?: unknown;
  kind?: unknown;
};

export class ApiClientError extends Error {
  readonly name = "ApiClientError";

  constructor(
    message: string,
    readonly code: string,
    readonly status?: number,
    readonly traceId?: string,
  ) {
    super(message);
  }
}

function randomHex(byteLength: number): string {
  const bytes = crypto.getRandomValues(new Uint8Array(byteLength));
  return Array.from(bytes, (value) => value.toString(16).padStart(2, "0")).join("");
}

function createTraceparent(): { header: string; traceId: string } {
  const traceId = randomHex(16);
  const spanId = randomHex(8);
  return { header: `00-${traceId}-${spanId}-01`, traceId };
}

function logWorkflow(
  level: "info" | "warn" | "error",
  event: string,
  details: Record<string, string | number | undefined>,
): void {
  if (level === "info" && process.env.NODE_ENV === "production") return;
  const logger = console[level];
  logger(`[NaariSakhi API] ${event}`, details);
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isHttpUrl(value: unknown): value is string {
  if (typeof value !== "string") return false;
  try {
    const url = new URL(value);
    return url.protocol === "http:" || url.protocol === "https:";
  } catch {
    return false;
  }
}

async function requestJson(
  endpoint: string,
  options: { method?: "GET" | "POST"; body?: unknown; signal?: AbortSignal } = {},
): Promise<unknown> {
  const method = options.method ?? "GET";
  const startedAt = performance.now();
  let baseUrl: string;
  try {
    baseUrl = getApiBaseUrl();
  } catch (error) {
    logWorkflow("error", "configuration_error", {
      endpoint,
      message: error instanceof Error ? error.message : "API configuration is invalid.",
    });
    throw error;
  }

  const trace = createTraceparent();
  const requestUrl = `${baseUrl}${endpoint}`;
  const controller = new AbortController();
  let timedOut = false;
  const timeoutId = window.setTimeout(() => {
    timedOut = true;
    controller.abort();
  }, API_REQUEST_TIMEOUT_MS);
  const relayAbort = () => controller.abort();
  if (options.signal?.aborted) controller.abort();
  options.signal?.addEventListener("abort", relayAbort, { once: true });

  logWorkflow("info", "request_started", {
    method,
    endpoint,
    apiOrigin: baseUrl,
    traceId: trace.traceId,
    timeoutMs: API_REQUEST_TIMEOUT_MS,
  });

  try {
    const response = await fetch(requestUrl, {
      method,
      headers: {
        Accept: "application/json",
        "Content-Type": "application/json",
        traceparent: trace.header,
      },
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
      cache: "no-store",
      signal: controller.signal,
    });
    const responseTraceparent = response.headers.get("traceparent") ?? undefined;

    let payload: unknown;
    try {
      payload = await response.json();
    } catch {
      logWorkflow("error", "response_parse_failed", {
        method,
        endpoint,
        apiOrigin: baseUrl,
        status: response.status,
        code: "invalid_response",
        traceId: trace.traceId,
        serverTraceparent: responseTraceparent,
      });
      throw new ApiClientError(
        "The backend returned an invalid JSON response.",
        "invalid_response",
        response.status,
        trace.traceId,
      );
    }

    const durationMs = Math.round((performance.now() - startedAt) * 10) / 10;
    if (!response.ok) {
      const errorPayload = payload as ApiErrorPayload;
      const code = typeof errorPayload?.error?.code === "string"
        ? errorPayload.error.code
        : "http_error";
      const message = typeof errorPayload?.error?.message === "string"
        ? errorPayload.error.message
        : `The backend returned HTTP ${response.status}.`;
      logWorkflow("error", "request_failed", {
        method,
        endpoint,
        apiOrigin: baseUrl,
        status: response.status,
        code,
        durationMs,
        traceId: trace.traceId,
        serverTraceparent: responseTraceparent,
      });
      throw new ApiClientError(message, code, response.status, trace.traceId);
    }

    logWorkflow("info", "request_succeeded", {
      method,
      endpoint,
      apiOrigin: baseUrl,
      status: response.status,
      durationMs,
      traceId: trace.traceId,
      serverTraceparent: responseTraceparent,
    });
    return payload;
  } catch (error) {
    if (error instanceof ApiClientError) throw error;

    if (options.signal?.aborted && !timedOut) {
      logWorkflow("info", "request_cancelled", {
        method,
        endpoint,
        apiOrigin: baseUrl,
        traceId: trace.traceId,
      });
      throw error;
    }

    const durationMs = Math.round((performance.now() - startedAt) * 10) / 10;
    const code = timedOut ? "request_timeout" : "network_error";
    const message = timedOut
      ? "The backend request timed out. Please try again."
      : "The backend could not be reached. Check the API URL and that the backend is running.";
    logWorkflow("error", "request_failed", {
      method,
      endpoint,
      apiOrigin: baseUrl,
      code,
      durationMs,
      traceId: trace.traceId,
    });
    throw new ApiClientError(message, code, undefined, trace.traceId);
  } finally {
    window.clearTimeout(timeoutId);
    options.signal?.removeEventListener("abort", relayAbort);
  }
}

function parsePromptCatalog(payload: unknown): Prompt[] {
  if (!isRecord(payload) || !Array.isArray((payload as PromptCatalogPayload).prompts)) {
    throw new ApiClientError("The backend prompt catalog has an invalid shape.", "invalid_response");
  }

  const records = (payload as { prompts: unknown[] }).prompts;
  if (records.length === 0) {
    throw new ApiClientError("The backend prompt catalog is empty.", "invalid_response");
  }

  const seenIds = new Set<string>();
  return records.map((item): Prompt => {
    if (
      !isRecord(item) ||
      typeof item.promptId !== "string" ||
      typeof item.topic !== "string" ||
      typeof item.question !== "string" ||
      !item.promptId.trim() ||
      !item.topic.trim() ||
      !item.question.trim() ||
      seenIds.has(item.promptId)
    ) {
      throw new ApiClientError("The backend prompt catalog contains an invalid entry.", "invalid_response");
    }
    seenIds.add(item.promptId);
    return {
      id: item.promptId,
      topic: item.topic,
      question: item.question,
      icon: getPromptIcon(item.promptId),
    };
  });
}

function parseChatResponse(payload: unknown): ChatResponse {
  if (!isRecord(payload)) {
    throw new ApiClientError("The backend chat response has an invalid shape.", "invalid_response");
  }

  const response = payload as RawChatResponse;
  const paragraphs = response.paragraphs;
  const bullets = response.bullets;
  const rawCitations = response.citations;
  if (
    !["answered", "insufficient_evidence"].includes(String(response.status)) ||
    !Array.isArray(paragraphs) ||
    !paragraphs.every((item) => typeof item === "string") ||
    !Array.isArray(rawCitations)
  ) {
    throw new ApiClientError("The backend chat response does not match its schema.", "invalid_response");
  }

  const citations: Citation[] = rawCitations.map((item) => {
    if (!isRecord(item) || typeof item.title !== "string" || !item.title.trim() || !isHttpUrl(item.url)) {
      throw new ApiClientError("The backend returned an invalid citation.", "invalid_response");
    }
    return { title: item.title, url: item.url };
  });

  if (bullets !== undefined && bullets !== null &&
      (!Array.isArray(bullets) || !bullets.every((item) => typeof item === "string"))) {
    throw new ApiClientError("The backend returned invalid answer bullets.", "invalid_response");
  }

  if (response.status === "answered" && (paragraphs.length === 0 || citations.length === 0)) {
    throw new ApiClientError("An answered response must include text and citations.", "invalid_response");
  }
  if (response.status === "insufficient_evidence" &&
      (citations.length !== 0 || response.kind !== "insufficient" || paragraphs.length !== 1)) {
    throw new ApiClientError("The insufficient-evidence response does not match its schema.", "invalid_response");
  }
  if (response.status === "answered" && response.kind != null) {
    throw new ApiClientError("An answered response cannot have an insufficient kind.", "invalid_response");
  }

  return {
    status: response.status as ChatResponse["status"],
    paragraphs: paragraphs as string[],
    bullets: Array.isArray(bullets) ? bullets as string[] : undefined,
    citations,
    kind: response.kind === "insufficient" ? "insufficient" : undefined,
  };
}

export async function requestPromptCatalog(signal?: AbortSignal): Promise<Prompt[]> {
  const payload = await requestJson(API_ENDPOINTS.prompts, { signal });
  try {
    return parsePromptCatalog(payload);
  } catch (error) {
    logWorkflow("error", "response_contract_failed", {
      endpoint: API_ENDPOINTS.prompts,
      code: error instanceof ApiClientError ? error.code : "invalid_response",
    });
    throw error;
  }
}

export async function requestChatResponse(promptId: PromptId): Promise<ChatResponse> {
  const payload = await requestJson(API_ENDPOINTS.chat, {
    method: "POST",
    body: { promptId },
  });
  try {
    return parseChatResponse(payload);
  } catch (error) {
    logWorkflow("error", "response_contract_failed", {
      endpoint: API_ENDPOINTS.chat,
      promptId,
      code: error instanceof ApiClientError ? error.code : "invalid_response",
    });
    throw error;
  }
}
