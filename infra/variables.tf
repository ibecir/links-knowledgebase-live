variable "database_url" {
  description = "The DigitalOcean database: postgresql://user:password@host:port/database?sslmode=require"
  type        = string
  sensitive   = true
}

variable "openrouter_api_key" {
  description = "OpenRouter API key, for ingesting links and answering questions."
  type        = string
  sensitive   = true
}

variable "name_prefix" {
  description = "Prefix of both service names. The names become their onrender.com subdomains."
  type        = string
  default     = "links-knowledgebase"
}

variable "region" {
  description = "Render region of the backend: frankfurt, ohio, oregon, singapore or virginia."
  type        = string
  default     = "frankfurt"
}

variable "repo_url" {
  description = "GitHub repository Render builds from."
  type        = string
  default     = "https://github.com/ibecir/links-knowledgebase-live"
}

variable "ai_embed_model" {
  description = "OpenRouter embedding model. After changing it, ingest every link again."
  type        = string
  default     = "nvidia/nemotron-3.5-embed-1b:free"
}

variable "ai_chat_model" {
  description = "OpenRouter chat model."
  type        = string
  default     = "google/gemma-4-31b-it:free"
}
