import { createBrowserRouter, redirect } from "react-router-dom";
import App from "./App";
import AuthPage from "./pages/AuthPage";
import TasksPage from "./pages/TasksPage";
import { userConfirmation, tasksLoader, authLoader } from "./utilities";

const router = createBrowserRouter([
  {
    path: "/",
    id: "root",
    element: <App />,
    hydrateFallbackElement: <p className="loading">Loading…</p>,
    loader: userConfirmation,
    children: [
      { index: true, element: <TasksPage />, loader: tasksLoader },
      { path: "auth", element: <AuthPage />, loader: authLoader },
      { path: "*", loader: () => redirect("/") },
    ],
  },
]);

export default router;
