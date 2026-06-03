const ErrorState = ({ message, onRetry }: { message: string; onRetry?: () => void }) => (
  <div className="card-surface border-red-100 bg-red-50 p-6">
    <h3 className="text-lg font-semibold text-red-700">Something went wrong</h3>
    <p className="mt-2 text-sm text-red-600">{message}</p>
    {onRetry ? (
      <button className="btn-secondary mt-4 border-red-200 bg-white text-red-700" onClick={onRetry}>
        Retry
      </button>
    ) : null}
  </div>
);

export default ErrorState;

