# The backend and the frontend on Render's free plan. See "Deploying" in README.md.

terraform {
  required_version = ">= 1.9"

  required_providers {
    render = {
      source  = "render-oss/render"
      version = "~> 1.9.2"
    }
  }
}

# Reads RENDER_API_KEY and RENDER_OWNER_ID from the environment.
provider "render" {}

resource "render_web_service" "backend" {
  name           = var.backend_name
  plan           = "free"
  region         = "frankfurt"
  root_directory = "backend"

  # The free plan has no pre-deploy command, so the migrations run here.
  start_command     = "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips='*'"
  health_check_path = "/api/health"

  runtime_source = {
    native_runtime = {
      repo_url            = var.repo_url
      branch              = "main"
      runtime             = "python"
      build_command       = "pip install -r requirements.txt"
      auto_deploy_trigger = "off" # GitHub Actions starts the deploys
    }
  }

  env_vars = {
    PYTHON_VERSION     = { value = "3.13.18" }
    DATABASE_URL       = { value = var.database_url }
    OPENROUTER_API_KEY = { value = var.openrouter_api_key }
    JWT_SECRET         = { generate_value = true }
    FRONTEND_ORIGIN    = { value = "https://${var.frontend_name}.onrender.com" }
  }

  lifecycle {
    # The provider cannot update free web services, only create and delete them:
    # https://github.com/render-oss/terraform-provider-render/issues/80
    # Change this service's settings in the Render dashboard.
    ignore_changes = all
  }
}

resource "render_static_site" "frontend" {
  name                = var.frontend_name
  repo_url            = var.repo_url
  branch              = "main"
  root_directory      = "frontend"
  build_command       = "npm ci && npm run build"
  publish_path        = "dist"
  auto_deploy_trigger = "off"

  env_vars = {
    VITE_API_BASE_URL = { value = "${render_web_service.backend.url}/api" }
  }

  # React Router handles the paths in the browser.
  routes = [
    { type = "rewrite", source = "/*", destination = "/index.html" }
  ]
}
