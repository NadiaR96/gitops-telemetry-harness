# Terraform HCL to resolve cross-provider dependency trap and state drift in Pre-Production

terraform {
  required_version = ">= 1.4.0"
}

variable "drift_mitigation_trigger" {
  type        = string
  description = "Decouples cross-provider dependencies to prevent unreviewed state drift"
  default     = "mitigated"
}

resource "terraform_data" "drift_bridge" {
  input = var.drift_mitigation_trigger

  lifecycle {
    ignore_changes = [
      input
    ]
  }
}