import { Component, type ReactNode } from "react";

type Props = {
  children: ReactNode;
};

type State = {
  error: Error | null;
};

export default class AppErrorBoundary extends Component<Props, State> {
  state: State = { error: null };

  static getDerivedStateFromError(error: Error): State {
    return { error };
  }

  render() {
    if (this.state.error) {
      return (
        <div style={{ padding: 24, fontFamily: "ui-sans-serif, system-ui, sans-serif" }}>
          <div style={{ background: "#dc2626", color: "#fff", padding: 12, borderRadius: 8 }}>
            Frontend error: {this.state.error.message}
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
