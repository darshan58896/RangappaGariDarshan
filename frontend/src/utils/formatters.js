export function formatCurrency(amount) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 2,
  }).format(Number(amount || 0));
}

export function formatDateTime(isoString) {
  if (!isoString) return "";
  const date = new Date(isoString);
  return new Intl.DateTimeFormat("en-US", {
    weekday: "short",
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(date);
}

export function toLocalDateTimeInputValue(isoString) {
  if (!isoString) return "";
  const date = new Date(isoString);
  const offsetMs = date.getTimezoneOffset() * 60000;
  return new Date(date.getTime() - offsetMs).toISOString().slice(0, 16);
}

export function isEventPast(isoString) {
  if (!isoString) return true;
  return new Date(isoString).getTime() <= Date.now();
}

const CATEGORY_STYLES = {
  concert: "bg-violet-50 text-violet-700 ring-violet-200",
  conference: "bg-sky-50 text-sky-700 ring-sky-200",
  sports: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  theatre: "bg-amber-50 text-amber-700 ring-amber-200",
};

export function getCategoryStyle(category) {
  const key = (category || "").toLowerCase();
  return CATEGORY_STYLES[key] || "bg-slate-100 text-slate-700 ring-slate-200";
}
