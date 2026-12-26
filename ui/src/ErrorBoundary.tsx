import { Component, type ErrorInfo, type ReactNode } from "react";

type Props = { children: ReactNode };
type State = { failed: boolean };

export default class ErrorBoundary extends Component<Props, State> {
  state: State = { failed: false };

  static getDerivedStateFromError(): State {
    return { failed: true };
  }

  componentDidCatch(_error: Error, _info: ErrorInfo): void {
    // Do not log component state or retrieved memory content.
  }

  render() {
    if (this.state.failed) {
      return (
        <main className="fatal-error" role="alert">
          <section className="panel">
            <h1>Dashboard error</h1>
            <p>The dashboard could not render this view. Your API key is held only in this page and was not saved.</p>
            <button className="primary-button" onClick={() => window.location.reload()}>Reload dashboard</button>
          </section>
        </main>
      );
    }
    return this.props.children;
  }
}
