resource "terraform_data" "dependency_drift_resolver" {
  input = "pre_production_safe_state"

  lifecycle {
    ignore_changes = [
      input
    ]
  }
}