const LoadingSpinner = ({ label = "Loading..." }: { label?: string }) => (
  <div className="flex min-h-[120px] flex-col items-center justify-center gap-3 text-brand-muted">
    <div className="h-10 w-10 animate-spin rounded-full border-4 border-indigo-100 border-t-brand-primary" />
    <p className="text-sm font-medium">{label}</p>
  </div>
);

export default LoadingSpinner;

