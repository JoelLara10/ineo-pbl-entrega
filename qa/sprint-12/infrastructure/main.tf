terraform {
  required_version = ">= 1.7, < 2.0"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.6"
    }
  }
}

provider "docker" {}

variable "environment_name" {
  type    = string
  default = "ineo-test-s12-joel"
  validation {
    condition     = can(regex("^ineo-test-s12-[a-z0-9-]+$", var.environment_name))
    error_message = "El entorno debe ser exclusivo y comenzar con ineo-test-s12-."
  }
}

variable "mongo_port" {
  type    = number
  default = 27122
  validation {
    condition     = contains([27122], var.mongo_port)
    error_message = "El Sprint 12 usa únicamente el puerto local aislado 27122 para Terraform."
  }
}

module "test_database" {
  source = "../../../infra/terraform/modules/test_database"
  name   = var.environment_name
  port   = var.mongo_port
}

output "mongo_uri" {
  value = module.test_database.uri
}

