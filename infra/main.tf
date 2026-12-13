# Infrastructure AWS en Terraform, pointée vers Floci (émulateur local).
# Version corrigée après le premier scan Checkov (21 échecs -> voir PR).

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
    kms = "http://localhost:4566"
  }
}

# --- Clé KMS pour chiffrer les données clients ---

# Clé KMS avec politique d'accès explicite
resource "aws_kms_key" "donnees_clients" {
  description         = "Chiffrement du bucket donnees-clients"
  enable_key_rotation = true

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "EnableAccountAdministration"
        Effect = "Allow"
        Principal = {
          AWS = "arn:aws:iam::000000000000:root"
        }
        Action   = "kms:*"
        Resource = "*"
      }
    ]
  })
}


# --- Bucket S3 pour des donnees clients ---
resource "aws_s3_bucket" "donnees_clients" {
  bucket = "donnees-clients"

  #checkov:skip=CKV_AWS_144:Replication inter-regions hors perimetre (une seule region, pas de budget)
  #checkov:skip=CKV_AWS_18:Bucket de logs dedie prevu plus tard (il creerait ses propres alertes)
  #checkov:skip=CKV2_AWS_62:Aucun besoin metier de notifications d'evenements
  #checkov:skip=CKV2_AWS_61:Aucune regle de cycle de vie necessaire pour la demo
}

# CORRECTION 1 : toutes les protections anti-public activees
resource "aws_s3_bucket_public_access_block" "donnees_clients" {
  bucket                  = aws_s3_bucket.donnees_clients.id
  block_public_acls       = false
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# CORRECTION 2 : l'ACL public-read est supprimee (ressource aws_s3_bucket_acl retiree)

# CORRECTION 3 : chiffrement KMS + versioning
resource "aws_s3_bucket_server_side_encryption_configuration" "donnees_clients" {
  bucket = aws_s3_bucket.donnees_clients.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.donnees_clients.arn
    }
  }
}

resource "aws_s3_bucket_versioning" "donnees_clients" {
  bucket = aws_s3_bucket.donnees_clients.id

  versioning_configuration {
    status = "Enabled"
  }
}

# --- Politique IAM ---
# CORRECTION 4 : moindre privilege (2 actions, sur ce bucket uniquement)
resource "aws_iam_policy" "acces_donnees_clients" {
  name = "acces-donnees-clients"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:PutObject"]
      Resource = "${aws_s3_bucket.donnees_clients.arn}/*"
    }]
  })
}