# GreenGrid Energy

Solar Farm Operations and Reliability Portal.

## Technologies

- AWS EC2
- Terraform
- Ansible
- Python Flask
- Docker
- Nginx
- GitHub Actions
- Prometheus and Grafana

## Application Features

- Solar facility monitoring
- Power generation summary
- Application health checks
- Application version
- Application logging

## Solar Facilities

| Facility | Generation | Status |
|---|---|---|
| Coimbatore | 480 kW | Operational |
| Madurai | 210 kW | Warning |
| Tirunelveli | 0 kW | Offline |

## API Endpoints

- `/health`
- `/api/facilities`
- `/api/summary`

## Deployment

The application is hosted on AWS EC2 using Docker and Nginx.

Infrastructure is provisioned using Terraform.
Server configuration is managed using Ansible.
