import { redirect } from "react-router-dom";
import { getMe, getTasks } from "./api";

// Root loader: resolves the logged-in user (or null)
export const userConfirmation = async () => {
  return await getMe();
};

// Tasks page loader: requires a session
export const tasksLoader = async () => {
  const user = await getMe();
  if (!user) return redirect("/auth");
  return await getTasks();
};

// Auth page loader: skip the form if already signed in
export const authLoader = async () => {
  const user = await getMe();
  if (user) return redirect("/");
  return null;
};

// Turn an axios/DRF error into a readable message
export const extractError = (err) => {
  const data = err.response?.data;
  if (!data) return err.message || "Something went wrong";
  if (typeof data === "string") return data;
  return Object.entries(data)
    .map(([field, msgs]) =>
      `${field}: ${Array.isArray(msgs) ? msgs.join(" ") : msgs}`
    )
    .join(" | ");
};
