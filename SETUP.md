# First steps for a non-Python person 🐍

## 1. Python, Git and Clone Repository

### Python

Download and install Python from the [official website](https://www.python.org/downloads/).

During installation, make sure to check **Add Python to PATH** if this option is available.

To verify that Python is installed, open a terminal and run:

```bash
python --version
```

### Git

Download and install Git from the [official website](https://git-scm.com/downloads).

### Clone the repository

Download the project code to your computer and navigate into the project folder:

```bash
git clone https://github.com/Vilczyca/WUDA.git
cd WUDA
```

## 2. Virtual Environment and Dependencies

Think of a virtual environment as an isolated, soundproof box for this specific project. It ensures that the Python libraries we install for this app don't mess up any other applications on your computer.

We use **uv** to manage Python dependencies and the virtual environment.

### What are `pyproject.toml` and `uv.lock`?

- **`pyproject.toml`** contains project configuration and information about the Python libraries the application needs.
- **`uv.lock`** records the exact versions of dependencies so that the same versions can be installed consistently on different computers.

Both files should be included in the repository. We use these files instead of `requirements.txt`.

### Install uv

Install uv by following the [official installation guide](https://docs.astral.sh/uv/getting-started/installation/).

### Install dependencies

From the project directory, run:

```bash
uv sync
```

This installs the project dependencies and prepares the `.venv` virtual environment automatically.

You do not need to activate `.venv` manually. Prefix commands with `uv run` to run them in the project environment, for example:

```bash
uv run python manage.py check
```

## 3. Running the Application Locally

### Prepare the database

Run the following command to apply the database migrations:

```bash
uv run python manage.py migrate
```

### Start the application

Start application with:

```bash
uv run python manage.py runserver
```

**Note**: For local development on Windows, use Django's development server. Docker runs the application using Gunicorn inside a Linux container.

Open your browser and go to:

[http://127.0.0.1:8000/](http://127.0.0.1:8000/)

The application should now be running! If you see a 404 page, everything is okay.

To stop the server, press `Ctrl + C` in the terminal.

**Next time:** Navigate to the project folder and run `uv run python manage.py runserver` again. You don't need to reinstall the dependencies or clone the repository.
## 4. Running with Docker

Docker Compose runs the application, database migrations, and PostgreSQL together in isolated containers without manually installing Python or PostgreSQL locally.

### Prerequisites

Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) and make sure a `.env` file with the required environment variables exists in the project directory. Do not commit this file if it contains secrets.

### Start the application

From the project directory, run:

```bash
docker compose up --build
```

This starts PostgreSQL, runs database migrations, and launches the Django application on port 8000.

Open your browser and go to:

[http://127.0.0.1:8000/](http://127.0.0.1:8000/)

To stop the containers, press `Ctrl + C` (or run `docker compose down`).

**Next time:** Run `docker compose up` without `--build` unless the code, dependencies, or `Dockerfile` have changed.

## 5. Deploying to Kubernetes (Helm)

Use the Helm chart in `charts/wuda` to deploy the application to a Kubernetes cluster (e.g., K3s) with `kubectl` and `helm` configured.

### Create namespace and secrets

Create a dedicated namespace and store sensitive credentials in a Kubernetes `Secret`:

```bash
kubectl create namespace wuda

kubectl create secret generic wuda-secrets \
  -n wuda \
  --from-literal=DJANGO__SECRET_KEY="$(openssl rand -base64 32)" \
  --from-literal=DB__USER='wuda_user' \
  --from-literal=DB__PASSWORD="$(openssl rand -base64 24)"
```

### Deploy with an in-cluster PostgreSQL database

```bash
helm upgrade --install wuda ./charts/wuda \
  -n wuda \
  --set existingSecret=wuda-secrets
```

**Note:** For reproducible production deployments, pin a specific commit tag from GHCR instead of `latest` by adding `--set image.tag=sha-<commit> --set image.pullPolicy=IfNotPresent`.

### Deploy with an external PostgreSQL database

Disable the bundled PostgreSQL instance and provide the external database host and name (credentials are read from `wuda-secrets`):

```bash
helm upgrade --install wuda ./charts/wuda \
  -n wuda \
  --set existingSecret=wuda-secrets \
  --set postgresql.enabled=false \
  --set externalDatabase.host="<db-host>" \
  --set externalDatabase.database="<db-name>"
```

### Verify the deployment

```bash
kubectl get pods -n wuda
```

Once the pods are `Running`, map `<cluster-ip> wuda.local` in your local `hosts` file and open:

[http://wuda.local/](http://wuda.local/)

### Uninstall

```bash
helm uninstall wuda -n wuda
kubectl delete namespace wuda
```

## Additional tools

### Code linting (Ruff)

Ruff checks Python code for style issues, unused imports, and other common errors.

```bash
uv run ruff check .
uv run ruff check . --fix
```