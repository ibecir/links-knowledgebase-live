# The names become the addresses, https://<name>.onrender.com, so nobody else may use them.
# .github/workflows/deploy.yml uses them too.
variable "backend_name" {
  type    = string
  default = "ibecir-link-manager-api"
}

variable "frontend_name" {
  type    = string
  default = "ibecir-link-manager"
}

variable "repo_url" {
  type    = string
  default = "https://github.com/ibecir/links-knowledgebase-live"
}
