import { CheckCircle2, AlertCircle, X } from "lucide-react";

export function Toast({ toast, onDismiss }) {
  if (!toast) return null;
  const isError = toast.type === "error";

  return (
    <div className="fixed bottom-5 right-5 z-50 max-w-sm animate-[fadeIn_0.2s_ease-out]">
      <div
        className={`flex items-start gap-3 rounded-xl border px-4 py-3 shadow-lg backdrop-blur-sm ${
          isError
            ? "border-rose-200 bg-rose-50/95 text-rose-900"
            : "border-emerald-200 bg-emerald-50/95 text-emerald-900"
        }`}
      >
        {isError ? (
          <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-rose-600" />
        ) : (
          <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" />
        )}
        <p className="text-sm font-medium leading-snug">{toast.message}</p>
        <button
          type="button"
          onClick={onDismiss}
          className="ml-2 rounded-md p-0.5 text-slate-400 hover:bg-black/5 hover:text-slate-700"
          aria-label="Dismiss notification"
        >
          <X className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
}
