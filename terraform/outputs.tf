output "backend_url" {
  value = render_web_service.backend.url
}

output "frontend_url" {
  value = render_static_site.frontend.url
}

# Render adds a suffix to the address when the name is taken. The backend would then refuse
# the frontend's requests, because it expects the address without it.
check "frontend_address" {
  assert {
    condition     = render_static_site.frontend.url == "https://${var.frontend_name}.onrender.com"
    error_message = "The frontend got another address. Set the backend's FRONTEND_ORIGIN to frontend_url in the Render dashboard."
  }
}
