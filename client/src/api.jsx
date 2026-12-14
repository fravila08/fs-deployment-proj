import axios from "axios";

const TOKEN_KEY = "token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (token) => localStorage.setItem(TOKEN_KEY, token);
export const clearToken = () => localStorage.removeItem(TOKEN_KEY);

export const api = axios.create({
  baseURL: "/api/v1",
  withCredentials: true
});

// Attach the token (when we have one) to every request
api.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Token ${token}`;
  }
  return config;
});

// ---------- Authentication ----------

export const register = async (email, password) => {
  const { data } = await api.post("auth/register/", { email, password });
  // setToken(data.token);
  return data;
};

export const logIn = async (email, password) => {
  const { data } = await api.post("auth/login/", { email, password });
  // setToken(data.token);
  return data;
};

export const logOut = async () => {
  try {
    await api.post("auth/logout/");
  } catch(err) {
    console.error(err)
  }
};

// Returns the current user, or null when there is no valid session
export const getMe = async () => {
  // if (!getToken()) return null;
  try {
    const { data } = await api.get("auth/me/");
    return data;
  } catch (err) {
    if ([401, 403].includes(err.response?.status)) {
      // clearToken();
      return null;
    }
    throw err;
  }
};

// ---------- Tasks CRUD ----------

export const getTasks = async () => {
  const { data } = await api.get("tasks/");
  return data;
};

export const getTask = async (id) => {
  const { data } = await api.get(`tasks/${id}/`);
  return data;
};

export const createTask = async (title) => {
  const { data } = await api.post("tasks/", { title });
  return data;
};

export const updateTask = async (id, changes) => {
  const { data } = await api.patch(`tasks/${id}/`, changes);
  return data;
};

export const deleteTask = async (id) => {
  await api.delete(`tasks/${id}/`);
};
