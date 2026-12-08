# FS Tasks

A small full-stack task manager. Users register, log in, and manage their own tasks.

| Layer | Tech |
|---|---|
| Frontend | React 19, React Router 7 (`createBrowserRouter` + loaders), Axios, Vite |
| Web server | Nginx (serves the SPA, proxies `/api/` to the backend) |
| Backend | Django 6, Django REST Framework (token auth), Gunicorn |
| Database | PostgreSQL 15 (alpine) |
| Orchestration | Docker Compose (`compose.dev.yml`, `compose.prod.yml`) |

---

## 1. System architecture

The browser only ever talks to Nginx on port 80. Nginx serves the built React app and forwards `/api/` calls to Django over the Docker network, so the app is same-origin and **needs no CORS**. The backend and database are not published to the host in production.

```mermaid
flowchart LR
    user(["Browser"])

    subgraph host["Docker host (compose network)"]
        direction LR
        subgraph fe["frontend container"]
            nginx["Nginx :80<br/>default.conf"]
            dist[("dist/<br/>static SPA build")]
        end
        subgraph be["backend container"]
            gunicorn["Gunicorn :8000<br/>Django + DRF"]
        end
        subgraph dbc["db container"]
            pg[("PostgreSQL :5432")]
        end
        vol[("tasks_data volume")]
    end

    user -->|"HTTP :80 (only published port in prod)"| nginx
    nginx -->|"/ and SPA routes"| dist
    nginx -->|"/api/ proxy_pass"| gunicorn
    gunicorn -->|"psycopg, host db"| pg
    pg --- vol
```

### Nginx routing (`client/default.conf`)

```mermaid
flowchart TD
    req["Incoming request"] --> q1{"Path starts with /api/ ?"}
    q1 -- yes --> proxy["proxy_pass http://backend:8000<br/>forwards Host, X-Real-IP,<br/>X-Forwarded-For, X-Forwarded-Proto"]
    q1 -- no --> q2{"File exists in<br/>/usr/share/nginx/html ?"}
    q2 -- yes --> file["Serve file<br/>(assets/*.js, *.css, favicon)"]
    q2 -- no --> idx["Serve index.html<br/>(React Router handles the route)"]
```

---

## 2. Frontend

### Route and loader structure

Routes are defined in `client/src/router.jsx`; loader functions live in `client/src/utilities.jsx`; every API call lives in `client/src/api.jsx`.

```mermaid
flowchart TD
    main["main.jsx<br/>RouterProvider"] --> router["router.jsx<br/>createBrowserRouter"]
    router --> root["Route '/' (id: root)<br/>element: App (header + Outlet)<br/>loader: userConfirmation<br/>hydrateFallback: Loading"]
    root --> tasks["Index route '/'<br/>TasksPage<br/>loader: tasksLoader"]
    root --> auth["Route '/auth'<br/>AuthPage<br/>loader: authLoader"]
    root --> star["Route '*'<br/>redirect to '/'"]

    tasks --> tcf["TaskCreateForm"]
    tasks --> td["TaskDisplay (per task)"]
    td --> modal["ConfirmDeleteModal"]
```

### Loader decisions

```mermaid
flowchart TD
    nav["Navigation to a URL"] --> rootL["userConfirmation<br/>getMe(): current user or null"]
    rootL --> where{"Which child route?"}

    where -- "'/'" --> tl["tasksLoader"]
    tl --> hasUser{"User logged in?"}
    hasUser -- no --> toAuth["redirect to /auth"]
    hasUser -- yes --> gt["getTasks()<br/>render TasksPage"]

    where -- "'/auth'" --> al["authLoader"]
    al --> hasUser2{"User logged in?"}
    hasUser2 -- yes --> toHome["redirect to /"]
    hasUser2 -- no --> form["render AuthPage"]
```

### Where the code lives

```mermaid
flowchart LR
    subgraph ui["UI"]
        App["App.jsx"]
        AuthPage["pages/AuthPage.jsx"]
        TasksPage["pages/TasksPage.jsx"]
        TCF["components/TaskCreateForm.jsx"]
        TD["components/TaskDisplay.jsx"]
        CDM["components/ConfirmDeleteModal.jsx"]
    end
    util["utilities.jsx<br/>loaders + extractError"]
    api["api.jsx<br/>axios instance + auth + tasks CRUD"]
    ls[("localStorage<br/>token")]
    backend["Django API<br/>/api/v1"]

    AuthPage --> api
    TasksPage --> api
    App --> api
    util --> api
    api <--> ls
    api --> backend
```

---

## 3. Authentication

Token authentication (DRF `TokenAuthentication`). The token is stored in `localStorage` and attached to every request by an Axios request interceptor as `Authorization: Token <key>`.

### Register / log in

```mermaid
sequenceDiagram
    autonumber
    actor U as User
    participant P as AuthPage
    participant A as api.jsx
    participant N as Nginx
    participant D as Django (client_app)
    participant DB as PostgreSQL

    U->>P: Submit email + password
    alt Register
        P->>A: register(email, password)
        A->>N: POST /api/v1/auth/register/
        N->>D: proxy
        D->>DB: INSERT Client (hashed password)
        D->>DB: INSERT Token
        D-->>A: 201 {email, token, tasks}
    else Log in
        P->>A: logIn(email, password)
        A->>N: POST /api/v1/auth/login/
        N->>D: proxy
        D->>DB: authenticate(email, password)
        alt Credentials valid
            D->>DB: get_or_create Token
            D-->>A: 200 {email, token, tasks}
        else Invalid
            D-->>A: 401 "No user matching credential"
        end
    end
    A->>A: localStorage.setItem("token", token)
    P->>P: navigate("/")
```

### Authenticated request and logout

```mermaid
sequenceDiagram
    autonumber
    participant C as React (loader or component)
    participant A as api.jsx (interceptor)
    participant D as Django (IsAuthenticated)

    C->>A: getTasks()
    A->>A: read token from localStorage
    A->>D: GET /api/v1/tasks/<br/>Authorization: Token abc123
    alt Token valid
        D-->>C: 200 only this user's tasks
    else Missing or bad token
        D-->>A: 401
        Note over A: getMe() clears the token<br/>and the loader redirects to /auth
    end

    C->>A: logOut()
    A->>D: POST /api/v1/auth/logout/
    D->>D: delete Token, end session
    D-->>A: 204
    A->>A: clear token (always, even on error)
```

---

## 4. Backend

### API

All endpoints are under `/api/v1/` and require a token unless noted.

| Method | Path | Purpose |
|---|---|---|
| POST | `auth/register/` | Create account, returns token (public) |
| POST | `auth/login/` | Log in, returns token (public) |
| POST | `auth/logout/` | Delete token |
| GET / PATCH | `auth/me/` | Current user / update email or password |
| GET / POST | `tasks/` | List own tasks / create a task |
| GET / PUT / PATCH / DELETE | `tasks/<id>/` | Read / replace / update / delete one task |

### Request handling

```mermaid
flowchart TD
    req["Request /api/v1/..."] --> urls["tasks_proj/urls.py"]
    urls --> a["auth/ -> client_app.urls"]
    urls --> t["tasks/ -> tasks_app.urls"]

    a --> av["Register, LogIn, LogOut, Me<br/>(client_app.views)"]
    t --> tv["AllTasks, ATask<br/>(tasks_app.views)"]

    av --> cs["ClientSerializer"]
    tv --> ts["TaskSerializer"]
    cs --> m1[("Client")]
    ts --> m2[("Task")]

    tv -. "always scoped:<br/>request.user.tasks.all()<br/>data['client'] = request.user.id" .-> m2
```

Ownership rule: task views never query `Task.objects` directly. They go through `request.user.tasks`, and inject `client` from the authenticated user, so users can only read or change their own tasks (a foreign id returns 404).

### Data model

```mermaid
erDiagram
    CLIENT ||--o{ TASK : "owns (related_name: tasks)"
    CLIENT ||--o| TOKEN : "has one (auth_token)"

    CLIENT {
        int id PK
        string email UK "USERNAME_FIELD"
        string password "hashed"
        bool is_staff
        bool is_superuser
    }
    TASK {
        int id PK
        int client_id FK "ON DELETE CASCADE"
        string title "regex: capitalised words only"
        bool completed "default false"
    }
    TOKEN {
        string key PK
        int user_id FK
    }
```

`Task.title` must match `^([A-Z][a-z]+ ?)+$`, so `Buy Milk` is valid and `buy milk` or `Buy 2 Milk` are rejected with `title: Enter a valid value.`

---

## 5. Docker environments

Two compose files, same three services. Pick one with `-f`.

```mermaid
flowchart TB
    subgraph dev["compose.dev.yml"]
        direction TB
        d_fe["frontend<br/>Dockerfile.dev<br/>Nginx + Node, 'npm run watch' in background<br/>port 80<br/>bind mounts: ./client, ./client/dist"]
        d_be["backend<br/>Dockerfile.dev -> start_server_dev.sh<br/>collectstatic, makemigrations, migrate<br/>gunicorn 3 workers + --reload<br/>port 8000, bind mount ./server"]
        d_db["db<br/>postgres:15-alpine<br/>port 5433 on host"]
    end

    subgraph prod["compose.prod.yml"]
        direction TB
        p_fe["frontend<br/>Dockerfile.prod<br/>nginx:alpine + default.conf + committed dist/<br/>port 80 only<br/>restart: unless-stopped"]
        p_be["backend<br/>Dockerfile.prod -> start_server_prod.sh<br/>migrate, then exec gunicorn 2 workers<br/>not published, no bind mounts<br/>restart: unless-stopped"]
        p_db["db<br/>postgres:15-alpine<br/>not published<br/>restart: unless-stopped"]
    end
```

### Startup order

```mermaid
sequenceDiagram
    participant C as docker compose up
    participant DB as db
    participant BE as backend
    participant FE as frontend

    C->>DB: start (env_file: server/.env)
    loop every 5s, up to 10 retries
        C->>DB: pg_isready -U $POSTGRES_USER -d $POSTGRES_DB
    end
    DB-->>C: healthy
    C->>BE: start (depends_on db: healthy)
    BE->>BE: migrate (dev also: collectstatic, makemigrations)
    BE->>BE: gunicorn listening on :8000
    C->>FE: start (depends_on backend)
    FE->>FE: nginx serving on :80
```

### Configuration

All services read `server/.env` (git-ignored, written by hand per environment):

| Variable | Used by | Notes |
|---|---|---|
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | db, backend | Healthcheck uses these, no hard-coded names |
| `SECRET_KEY` | backend | Use a fresh value in production |
| `DEBUG` | backend | Parsed as `== "true"` after lowercasing; defaults to on if unset |
| `ALLOWED_HOSTS` | backend | Comma-separated; must include the host you browse to (Nginx forwards `Host`) |
| `CORS_ALLOWED_ORIGINS` | backend | Comma-separated; must be set to valid URLs (an empty value fails the corsheaders check), but is unused by same-origin traffic |

---

## 6. Deploying to AWS EC2 (t3.micro)

The frontend is built locally and committed as `client/dist`, so the instance never runs Node. The instance builds only the small backend image.

```mermaid
flowchart LR
    subgraph local["Your machine"]
        code["Edit code"] --> build["cd client && npm run build"]
        build --> commit["git add -A (includes client/dist)<br/>git commit, git push"]
    end

    gh[("GitHub repo")]

    subgraph ec2["EC2 t3.micro (1 GiB RAM)"]
        clone["git clone / git pull"] --> env["write server/.env by hand<br/>(never committed)"]
        env --> up["docker compose -f compose.prod.yml<br/>up -d --build"]
    end

    commit --> gh --> clone
    up --> web(["http://EC2 public IP :80"])
```

**One-time instance setup:** install Docker + compose plugin, `sudo systemctl enable docker` (so `restart: unless-stopped` survives reboots), add a 1-2 GB swap file, security group open on 80 (and 443 later) with SSH only from your IP.

**Every release:** rebuild `dist`, commit it, push; on EC2 `git pull` then `docker compose -f compose.prod.yml up -d --build`. Commit any new Django migration files generated in dev, because prod runs `migrate` but never `makemigrations`.

Not included yet: HTTPS. Tokens and passwords travel over plain HTTP until a domain and certificate (Caddy or certbot) are added.

---

## 7. Running locally

```bash
# Development: live-rebuilding frontend, auto-reloading backend
docker compose -f compose.dev.yml up --build
# App: http://localhost   API direct: http://localhost:8000   Postgres: localhost:5433

# Production-like
docker compose -f compose.prod.yml up -d --build
# App: http://localhost

# Frontend only (from client/)
npm run dev      # Vite dev server (needs its own proxy to reach the API)
npm run build    # writes client/dist
npm run lint
```

Dev and prod share the `tasks_data` volume (same project name), so accounts created in one are visible in the other. Stop one stack before starting the other, since both use port 80.
