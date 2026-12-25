variable "database_url" {
  description = "Connection string of the database linkknoledgebase on DigitalOcean."
  type        = string
  sensitive   = true

  validation {
    condition     = can(regex("^postgresql://.+/linkknoledgebase\\?sslmode=require$", var.database_url))
    error_message = "Expected postgresql://user:password@host:port/linkknoledgebase?sslmode=require (not defaultdb)."
  }
}

variable "openrouter_api_key" {
  description = "Key for the AI models, from https://openrouter.ai/settings/keys."
  type        = string
  sensitive   = true
}

# The names become the addresses, https://<name>.onrender.com, so nobody else may use them.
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
