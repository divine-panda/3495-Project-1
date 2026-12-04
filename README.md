# Project 2

## Overview

This project extends the microservices application developed for **ACIT 3495 Project 1** by deploying it to Google Kubernetes Engine (GKE).

The main goal of Project 2 was to containerize and deploy the existing microservices application to a Kubernetes cluster, configure internal and external communication, implement resource management and health checks, and demonstrate horizontal scaling using Kubernetes Horizontal Pod Autoscaling (HPA).

The project also includes load testing to evaluate application performance under different workloads and compare fixed replica configurations against HPA-enabled configurations.

### Reuse of Project 1

This repository was originally created for Project 1 and was reused as the foundation for Project 2. The existing application source code and microservice functionality were retained, while the repository was extended with Kubernetes manifests, GKE deployment configuration, HPA resources, and load-testing scripts.

## Architecture Overview

The application consists of the following components:

| Component | Description |
|---|---|
| Auth Service | Handles user registration, login, and authentication using JWT. |
| Enter Data Service | Accepts user height submissions. |
| Analytics Service | Processes and calculates analytics using stored data. |
| Show Results Service | Retrieves and displays application results. |
| MySQL | Stores user and height information. |
| MongoDB | Stores analytics data. |
| HAProxy | Provides external access and routes requests to the application services. |

The application is deployed to a Google Kubernetes Engine cluster in the `project2` namespace.

Application services communicate internally through Kubernetes Services. HAProxy provides external access to the application.

## Cloud Environment

The project was deployed using the following GCP configuration:

- **Cloud Platform:** Google Cloud Platform
- **Kubernetes Service:** Google Kubernetes Engine (GKE)
- **Project ID:** `acit3495-project2-516403`
- **Cluster Name:** `acit3495-cluster`
- **Zone:** `us-west1-a`
- **Namespace:** `project2`
- **Machine Type:** `e2-standard-2`
- **Container Registry:** Google Artifact Registry

## Kubernetes Deployment

### Prerequisites

Before deploying the application, ensure the following tools are installed and configured:

- Google Cloud CLI (`gcloud`)
- `kubectl`
- Docker
- Access to the GCP project and Artifact Registry

### 1. Clone the Repository

```bash
git clone https://github.com/divine-panda/3495-Project-1.git
cd 3495-Project-1
```

### 2. Connect to the GKE Cluster

Authenticate with Google Cloud and retrieve the cluster credentials:

```bash
gcloud auth login

gcloud config set project acit3495-project2-516403

gcloud container clusters get-credentials acit3495-cluster \
  --zone us-west1-a \
  --project acit3495-project2-516403
```

Verify the connection:

```bash
kubectl get nodes
```

### 3. Apply the Kubernetes Manifests

The Kubernetes configuration files are located in the `kubernetes/` directory.

Apply the namespace and application resources using the appropriate manifest files:

```bash
kubectl apply -f <path-to-main-kubernetes-manifests>
```

The deployment includes:

- Kubernetes Deployments
- Kubernetes Services
- PersistentVolumeClaims for MySQL and MongoDB
- Resource requests and limits
- Readiness and liveness probes
- HAProxy external access
- Horizontal Pod Autoscalers

**Note:** Apply the main deployment manifests, not the files inside `fixed-scale-testing/`. That folder contains supporting files for the fixed-replica comparison tests.

### 4. Verify the Deployment

Check the pods:

```bash
kubectl get pods -n project2
```

Check the deployments:

```bash
kubectl get deployments -n project2
```

Check the services:

```bash
kubectl get services -n project2
```

Check persistent storage:

```bash
kubectl get pvc -n project2
```

Check the Horizontal Pod Autoscalers:

```bash
kubectl get hpa -n project2
```

Wait until the application pods are ready before testing the application.

## Accessing the Application

HAProxy provides external access to the application.

Retrieve the external IP address:

```bash
kubectl get svc -n project2
```

Look for the external IP assigned to the HAProxy service.

The application endpoints are exposed through the following ports:

| Service | Port |
|---|---|
| Authentication | 5001 |
| Enter Data | 5002 |
| Show Results | 5004 |

For example, the authentication endpoint can be accessed at:

```text
http://<EXTERNAL-IP>:5001
```

The Enter Data and Show Results services are accessible through their respective ports.

## Load Testing

The repository includes a Python load-testing script named `load_test.py`.

The script sends requests through HAProxy to test the authentication and data submission workflow.

The default configuration is:

- **Requests:** 100
- **Workers:** 10
- **Authentication URL:** `http://136.69.174.216:5001`
- **Enter Data URL:** `http://136.69.174.216:5002`

Run the script from the repository directory:

```bash
python load_test.py
```

The script supports configurable workloads through environment variables:

```bash
LOAD_TEST_REQUESTS=200 LOAD_TEST_WORKERS=20 python load_test.py
```

The test results include:

- Successful and failed transactions
- Total test duration
- Transactions per second
- Average response time
- Median response time
- 95th percentile response time

The script can be used to test different workload sizes and observe how the application responds.

## Inspecting Horizontal Pod Autoscaling

The application uses Kubernetes Horizontal Pod Autoscalers to scale selected microservices based on CPU utilization.

The configured HPA settings are:

- **Target CPU Utilization:** 60%
- **Minimum Replicas:** 1
- **Maximum Replicas:** 3

View the HPA status:

```bash
kubectl get hpa -n project2
```

View detailed information about an HPA:

```bash
kubectl describe hpa auth-service -n project2
```

Watch the HPA and replica counts while running a load test:

```bash
kubectl get hpa -n project2 --watch
```

In another terminal, monitor the pods:

```bash
kubectl get pods -n project2 --watch
```

These commands allow you to observe scale-out and scale-in behaviour as workload demand changes.

## Project 2 Testing

The project includes load-testing scenarios with different request volumes and worker counts.

It also includes a comparison between:

- **Fixed Replicas:** Authentication and Enter Data services run with a fixed replica count.
- **HPA Enabled:** Authentication and Enter Data services can automatically scale between 1 and 3 replicas based on CPU utilization.

The comparison evaluates transaction success, throughput, response times, CPU utilization, and replica changes.

## Repository Structure

The repository contains the original application source code along with the additional Project 2 deployment and testing files.

```text
3495-Project-1/
├── kubernetes/
│   ├── ... Kubernetes deployment and service manifests
│   └── fixed-scale-testing/
│       └── ... Fixed-replica comparison files
├── load_test.py
├── ... Application microservices
└── README.md
```

## Conclusion

Project 2 demonstrates how an existing microservices application can be deployed and managed using Kubernetes on GKE.

The implementation includes service communication, persistent storage, resource management, health probes, external access through HAProxy, and horizontal pod autoscaling.

Load testing was used to evaluate the application under different workloads and compare the behaviour of fixed replicas and HPA-enabled deployments.

# 3495 - Project 1

### Basic Data Collection and Analytics System

## Overview

This project is a Docker Compose application made up of four application services and two databases. Users can authenticate, enter data, and view calculated analytics results.

## Architecture

The application contains four application services and two databases:

| Component | Purpose | Port |
|---|---|---:|
| `auth_service` | Flask authentication and JWT tokens | 5001 |
| `enter_data` | Node.js interface for entering data | 5002 |
| `analytics_service` | Calculates analytics using stored height data | 5003 |
| `show_results` | Displays analytics results | 5004 |
| `mysql_db` | Stores user accounts and collected data | 3306 |
| `mongo_db` | Stores computed analytics results | 27017 |

The four application services handle authentication, data entry, analytics, and results display. MySQL and MongoDB provide data storage.

The services communicate over the Docker Compose network. JWT authentication is used to protect analytics requests. The authentication and analytics services must use the same `JWT_SECRET_KEY`.

## Prerequisites

Install:
- Docker Desktop
- Docker Compose (included with current Docker Desktop versions)

## Configuration

1. Open the project root directory.
2. Create a `.env` file using the environment variables required by your Compose configuration.
3. Configure the MySQL credentials, database name, MongoDB URI, and `JWT_SECRET_KEY`.
4. Ensure the same `JWT_SECRET_KEY` is passed to both `auth_service` and `analytics_service`.

Keep `.env` out of version control. Do not commit passwords, JWT secrets, or other credentials.

## Deployment

Run these commands from the directory containing `docker-compose.yml`.

### 1. Build and start the application

```bash
docker compose up -d --build
```

### 2. Check service status

```bash
docker compose ps
```

Wait until the services report healthy, where health checks are configured.

### 3. Check logs if a service fails

```bash
docker compose logs --tail=100
```

To inspect an individual service:

```bash
docker compose logs --tail=100 auth_service
docker compose logs --tail=100 analytics_service
docker compose logs --tail=100 show_results
```

### 4. Access the application

- **Authentication Service (port 5001):** http://localhost:5001  
  Displays `Auth Service is running! Available routes: /register, /login, /protected`.

- **Enter Data (port 5002):** http://localhost:5002  
  Provides the interface for entering data.

- **Analytics Service (port 5003):** http://localhost:5003  
  Displays `Analytic Service is running! Available routes: /compute_analytics`.

- **Results Page (port 5004):** http://localhost:5004  
  Displays the analytics results.

Login through `/login` path and follow the application's workflow to enter data and view results.

Health endpoints are available at `/health` on the services that implement them.

### 5. Stop the application

```bash
docker compose down
```

This stops and removes the containers and Compose network. Named database volumes, if configured, are normally retained.

To remove database volumes as well, use `docker compose down -v`. **Warning:** this can permanently delete stored database data.

## Docker optimization

The `auth_service` uses a multi-stage Dockerfile, a Python virtual environment, a slim runtime image, and a non-root application user. Its measured image disk usage decreased from 1.56 GB to 266 MB, approximately an 83% reduction.

A `.dockerignore` file excludes unnecessary files from the build context, including `.env`, Python cache files, and local virtual environments.

## Multiarchitecture support

The Python and Node.js base images used by the project provide ARM64 and AMD64 variants. To distribute a single image that supports both architectures, build and publish it using Docker Buildx with `linux/amd64` and `linux/arm64` platforms.

## Basic Visual Diagram

![Application architecture](images/basic-diagram.png)

**Description**
Each component is running in its own Docker container. A user logs in through auth_service (:5001), which issues an access token. enter_data (:5002) and show_results (:5004) both require that token, and the “verify” arrows show this requirement: those two services can’t be accessed without a valid token from auth_service.

Submitted data from enter_data is stored in MySQL, which auth_service also uses for user records. analytics_service (:5003) reads the data from MySQL, calculates the results, and saves them to MongoDB. show_results then reads from MongoDB and calls analytics_service to display the results to the user.

## Troubleshooting

- **HTTP 401:** Check that the request includes a valid JWT and that the services use the same `JWT_SECRET_KEY`.
- **HTTP 500:** Inspect the logs for the service handling the failed request.
- **Database connection errors:** Check database health, environment variables, and service names in `docker-compose.yml`.
- **Service not ready:** Run `docker compose ps` and inspect its logs before restarting it.
