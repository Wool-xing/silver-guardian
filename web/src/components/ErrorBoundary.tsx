import { Component } from "react";
import { useTranslation } from "react-i18next";

interface Props { children: React.ReactNode; fallback?: React.ReactNode; }
interface State { error: Error | null; hasError: boolean; }

class ErrorBoundaryClass extends Component<Props, State> {
  state: State = { error: null, hasError: false };

  static getDerivedStateFromError(error: Error): State {
    return { error, hasError: true };
  }

  handleRetry = () => {
    this.setState({ error: null, hasError: false });
  };

  handleReload = () => {
    window.location.reload();
  };

  render() {
    if (this.state.hasError) {
      if (this.props.fallback) return this.props.fallback;
      return (
        <ErrorFallback
          errorMessage={this.state.error?.message}
          onRetry={this.handleRetry}
          onReload={this.handleReload}
        />
      );
    }
    return this.props.children;
  }
}

function ErrorFallback({ errorMessage, onRetry, onReload }: { errorMessage?: string; onRetry: () => void; onReload: () => void }) {
  const { t } = useTranslation();
  return (
    <div className="flex items-center justify-center min-h-[50vh]">
      <div className="text-center bg-white rounded-xl border border-gray-100 p-8 max-w-md shadow-sm">
        <div className="text-5xl mb-4">&#x26A0;&#xFE0F;</div>
        <h2 className="text-lg font-semibold text-gray-800 mb-2">{t("errorBoundary.title")}</h2>
        <p className="text-sm text-gray-500 mb-6 break-all">
          {errorMessage || t("errorBoundary.unknownError")}
        </p>
        <div className="flex gap-3 justify-center">
          <button onClick={onRetry} className="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors">
            {t("common.retry")}
          </button>
          <button onClick={onReload} className="px-4 py-2 bg-white border border-gray-200 text-gray-600 text-sm rounded-lg hover:bg-gray-50 transition-colors">
            {t("common.reload")}
          </button>
        </div>
      </div>
    </div>
  );
}

export default ErrorBoundaryClass;
