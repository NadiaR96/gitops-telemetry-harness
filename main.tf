resource "terraform_data" "cross_provider_dependency_barrier" {
  input = {}

  lifecycle {
    ignore_changes = [input]
  }
}