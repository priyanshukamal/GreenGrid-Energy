# ---------------------------------------
# Latest Amazon Linux 2023 AMI
# ---------------------------------------

data "aws_ami" "amazon_linux" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-2023.*-x86_64"]
  }

  filter {
    name   = "architecture"
    values = ["x86_64"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}


# ---------------------------------------
# VPC
# ---------------------------------------

resource "aws_vpc" "main" {
  cidr_block           = "10.50.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name = "greengrid-vpc"
  }
}


# ---------------------------------------
# Public Subnet
# ---------------------------------------

resource "aws_subnet" "public" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.50.1.0/24"
  map_public_ip_on_launch = true

  tags = {
    Name = "greengrid-public-subnet"
  }
}


# ---------------------------------------
# Internet Gateway
# ---------------------------------------

resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "greengrid-igw"
  }
}


# ---------------------------------------
# Public Route Table
# ---------------------------------------

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }

  tags = {
    Name = "greengrid-public-rt"
  }
}


# ---------------------------------------
# Route Table Association
# ---------------------------------------

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}


# ---------------------------------------
# Security Group
# ---------------------------------------

resource "aws_security_group" "web" {
  name        = "greengrid-web-sg"
  description = "GreenGrid web server security group"
  vpc_id      = aws_vpc.main.id

  # Allow HTTP access
  ingress {
    description = "HTTP access"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Allow SSH only from your approved IP
  ingress {
    description = "SSH access"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.ssh_cidr]
  }

  # Allow outgoing traffic
  egress {
    description = "Outbound access"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "greengrid-web-sg"
  }
}


# ---------------------------------------
# EC2 Instance
# ---------------------------------------

resource "aws_instance" "web" {
  ami                         = data.aws_ami.amazon_linux.id
  instance_type               = var.instance_type
  subnet_id                   = aws_subnet.public.id
  vpc_security_group_ids      = [aws_security_group.web.id]
  associate_public_ip_address = true

  # Existing AWS SSH key pair
  key_name = var.ssh_key_name

  # Require IMDSv2
  metadata_options {
    http_tokens = "required"
  }

  # Encrypted root storage
  root_block_device {
    volume_size = 8
    volume_type = "gp3"
    encrypted   = true
  }

  tags = {
    Name = "greengrid-web-server"
  }
}