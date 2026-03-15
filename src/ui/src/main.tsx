import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";

import AppErrorBoundary from "./AppErrorBoundary";
import App from "./App";
import "./index.css";

const queryClient = new QueryClient();

const bootMessage = document.getElementById("boot-message");
window.addEventListener("error", (event) => {
  if (bootMessage) {
    bootMessage.textContent = `Frontend error: ${event.message}`;
  }
});

const root = createRoot(document.getElementById("root")!);
root.render(
  <QueryClientProvider client={queryClient}>
    <AppErrorBoundary>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </AppErrorBoundary>
  </QueryClientProvider>
);
