variable "aws_region" {
  description = "AWS deployment region"
  type        = string
  default     = "ap-south-1"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.micro"
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "greengrid"
}

variable "ssh_key_name" {
  description = "Name of an existing approved EC2 key pair"
  type        = string
}

variable "ssh_cidr" {
  description = "Approved public IP range for SSH access"
  type        = string
}

