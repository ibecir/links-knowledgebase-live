locals {
  api_name = "${var.name_prefix}-api"
  app_name = "${var.name_prefix}-app"

  # Render uses the service name as the subdomain if it is free. The backend needs both hosts
  # before they exist, so they are built from the names; the outputs check that they are right.
  api_host = "${local.api_name}.onrender.com"
  app_url  = "https://${local.app_name}.onrender.com"
}

# Signs the session tokens. Generated once and kept in the state.
resource "random_password" "jwt_secret" {
  length  = 48
  special = false
}

resource "render_web_service" "api" {
  name              = local.api_name
  plan              = "free"
  region            = var.region
  root_directory    = "backend"
  health_check_path = "/api/health"

  # The free plan has no pre-deploy command, so migrations run at every start.
  start_command = "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT"

  runtime_source = {
    native_runtime = {
      repo_url            = var.repo_url
      branch              = "main"
      auto_deploy_trigger = "off" # GitHub Actions deploys
      runtime             = "python"
      build_command       = "pip install -r requirements.txt"
    }
  }

  env_vars = {
    PYTHON_VERSION = { value = "3.13.5" }
    # The app uses psycopg 3, so the URL needs its scheme.
    DATABASE_URL    = { value = replace(var.database_url, "/^postgres(ql)?:\\/\\//", "postgresql+psycopg://") }
    JWT_SECRET      = { value = random_password.jwt_secret.result }
    FRONTEND_ORIGIN = { value = local.app_url }
    MCP_PUBLIC_HOST = { value = local.api_host }
    AI_BASE_URL     = { value = "https://openrouter.ai/api/v1" }
    AI_API_KEY      = { value = var.openrouter_api_key }
    AI_EMBED_MODEL  = { value = var.ai_embed_model }
    AI_CHAT_MODEL   = { value = var.ai_chat_model }
  }
}

resource "render_static_site" "app" {
  name                = local.app_name
  repo_url            = var.repo_url
  branch              = "main"
  auto_deploy_trigger = "off" # GitHub Actions deploys
  root_directory      = "frontend"
  build_command       = "npm ci && npm run build"
  publish_path        = "dist"

  env_vars = {
    NODE_VERSION      = { value = "24" }
    VITE_API_BASE_URL = { value = "${render_web_service.api.url}/api" } # built into the page
  }

  # React Router: every path serves index.html, so reloading /teams works.
  routes = [
    {
      type        = "rewrite"
      source      = "/*"
      destination = "/index.html"
    },
  ]
}
