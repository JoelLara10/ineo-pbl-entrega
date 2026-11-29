export function safeAnalysisError(value, fallback) {
  if (typeof value !== 'string' || value.length > 250 ||
      /traceback|exception|password|\bpwd\b|token|secret|api[_ -]?key|mongodb|jdbc|https?:|[A-Z]:\\|\/(?:var|home|app|usr)\//i.test(value)) return fallback;
  return value || fallback;
}
