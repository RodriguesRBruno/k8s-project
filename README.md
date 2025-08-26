# k8s-project
This is a small project for learning Kubernetes. It is a simple app that takes a file of up to 1 MB in size (can be customized via Env Vars, up to 1 GB) and stores the file content as binary data in a PostgreSQL database. Depending on the endpoint for the submission, the file may be encrypted with a symmetric encryption scheme. If encrypted, the key is also returned in the response, never stored on server side. Files can be downloaded back by providing the data ID obtained in the upload response. They can also be decrypted, in which case the decryption key must be provided. This is just a toy example and **SHOULD NOT BE TAKEN AS A CRYTOGRAPHICALLY SAFE APPLICATION!** :)

Much of the FastAPI work in this respository was based off the [FastAPI Full Stack Template repo](https://github.com/fastapi/full-stack-fastapi-template). The app can be deployed using Kubernetes as described below.

## Kubernetes deployment
Deployment was tested locally using minikube. [Install instructions are available in the official minikube website.](https://minikube.sigs.k8s.io/docs/start/)

With minikube installed, the cluster can be started with the command:
```
minikube start --nodes <number_of_nodes>
```

### Starting the database
***IMPORTANT!* Database configuration, including the username and password, are avaiable in the ConfigMap located at `k8s/database/postgres-config.yaml`. Make sure to change the configuration, or at least the password, from the values provided!**

Once minikube finishes deploying the cluster, the database may be initialized with the following command. This command will apply all the YAML configurations in the `k8s/database` directory, which include a  `ConfigMap` object with environment configurations, the `Persistent Volume` and `Persistent Volume Claim` necessary for persistent storage and finally the database itself, which includes both a `Deployment` and a `Service` which allows the main application to access the dabase.

```
kubectl apply -f k8s/database/
```

After a short time, the database `Service` and `Pods` will be running. Their status can be checked via the `kubectl get services` or `kubectl get pods` commands.
If something goes wrong, the `kubectl inspect <pod or service> <resource_name>` or `kubect log <pod_name>` commands may be useful for debugging.

### Starting the File Store App
***IMPORTANT!* Database configuration, including the username and password, are avaiable in the ConfigMap located at `k8s/file-store/file-store-config.yaml`. Make sure the configurations here match what was used in the previous step!**

After initializing the database, the File Store app itself can also be initialized with the following command. This command will apply all the YAML configurations in the `k8s/file-store` directory, which include a `ConfigMap` object with environment configurations and the `Deployment` and `Service` necessary to run and expose the File-Store app. With `minikube`, and additional step is necessary to expose the service outside of the cluster, which will be described in the following section.

```
kubectl apply -f k8s/file-store/
```

After a short time, the File Store App `Service` and `Pods` will be running. Their status can be checked via the `kubectl get services` or `kubectl get pods` commands.
If something goes wrong, the `kubectl inspect <pod or service> <resource_name>` or `kubect log <pod_name>` commands may be useful for debugging.

### Exposing the File Store App with Minikube
***IMPORTANT!* This section can only be successfully executed after at least one Pod of the File Store App is up and running. Make sure to check pod status with `kubectl get pods` before proceeding!**

By default, `minikube` services will not be exposed outside of the cluster. First, get the name of the File Store app Service by running the `kubectl get services` command. If no change was made to the provided YAML configuration files, this name will be `file-store-service`.

Then, on a **separate terminal**, execute the following command: (If the service name was altered, modify it accordingly)
```
minikube service file-store-service --url
```

The terminal should then output a localhost link, including the exposed port, to access the App. Clicking the provided link should open it in your browser.
The app's initial page will be a simple OpenAPI documentation, which can then be used to send requests to the app.

### Running with Docker Compose
This app can also be run on Docker Compose, which was very helpful during development for debugging, as simply spinning up two Containers via Docker Compose is considerably faster than
starting a Kubernetes cluster. First, make a copy of the `.env.example` file, rename it to `.env` and change the values inside to those of your liking (specially the database password!).

Then, starting the app via Docker compose is as simple as running

```
docker compose up
````

A development Docker compose configuration is also available. The only modification is that it mounts the `src/app` directory to the File Store App container, allowing for quicker testing of code changes. This version can be executed by instead running:

```
docker compose -f docker-compose-dev.yaml up
```
