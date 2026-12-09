# Infrastructure AWS en Terraform, pointée vers Floci (émulateur local).
# CONTIENT DES MAUVAISES CONFIGURATIONS VOLONTAIRES (à détecter avec Checkov).

provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  s3_use_path_style           = true

  endpoints {
    s3  = "http://localhost:4566"
    iam = "http://localhost:4566"
    sts = "http://localhost:4566"
  }
}

# --- Bucket S3 pour des donnees clients ---
resource "aws_s3_bucket" "donnees_clients" {
  bucket = "donnees-clients"
}

# MISCONFIG 1 : bucket PUBLIC (toutes les protections anti-public desactivees)
resource "aws_s3_bucket_public_access_block" "donnees_clients" {
  bucket                  = aws_s3_bucket.donnees_clients.id
  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

# MISCONFIG 2 : acces public en lecture accorde explicitement
resource "aws_s3_bucket_acl" "donnees_clients" {
  bucket = aws_s3_bucket.donnees_clients.id
  acl    = "public-read"
}

# MISCONFIG 3 (implicite) : aucun chiffrement ni versioning defini

# --- Politique IAM ---
# MISCONFIG 4 : permissions bien trop larges (tous les droits sur tout)
resource "aws_iam_policy" "acces_total" {
  name = "acces-total"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "*"
      Resource = "*"
    }]
  })
}
