output "api_url" {
  value = render_web_service.api.url

  precondition {
    condition     = render_web_service.api.url == "https://${local.api_host}"
    error_message = "Render gave the backend another address, because the name was taken. Set another name_prefix and apply again."
  }
}

output "app_url" {
  value = render_static_site.app.url

  precondition {
    condition     = render_static_site.app.url == local.app_url
    error_message = "Render gave the frontend another address, because the name was taken. Set another name_prefix and apply again."
  }
}

output "api_service_id" {
  value = render_web_service.api.id
}

output "app_service_id" {
  value = render_static_site.app.id
}
