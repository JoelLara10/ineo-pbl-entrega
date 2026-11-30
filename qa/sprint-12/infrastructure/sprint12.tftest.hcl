mock_provider "docker" {}

run "uses_only_the_isolated_s12_loopback_database" {
  command = plan

  variables {
    environment_name = "ineo-test-s12-joel"
    mongo_port       = 27122
  }

  assert {
    condition     = output.mongo_uri == "mongodb://127.0.0.1:27122/"
    error_message = "Terraform solo debe exponer la URI local aislada del Sprint 12."
  }
}

run "rejects_non_s12_resource_names" {
  command = plan

  variables {
    environment_name = "production"
    mongo_port       = 27122
  }

  expect_failures = [var.environment_name]
}

run "rejects_unapproved_database_ports" {
  command = plan

  variables {
    environment_name = "ineo-test-s12-joel"
    mongo_port       = 27017
  }

  expect_failures = [var.mongo_port]
}

