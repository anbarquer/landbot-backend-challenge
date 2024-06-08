# Landbot backend challenge

## Contents

* [Prerequisites](#prerequisites)
* [Deployment](#deployment)
* [Local development](#local-development)
* [Challenge setup](#challenge-setup)
* [Challenge commentary](#challenge-commentary)
* [CLI commands](#cli-commands)
* [Swagger UI](#swagger-ui)
* [Code style](#code-style)
* [License](#license)
* [Versioning](#versioning)
* [Acknowledgments](#acknowledgments)


## Prerequisites

### Python

You can use [pyenv](https://github.com/pyenv/pyenv) to manage multiple Python interpreters. This project uses Python **v3.11.X**

[Pyenv command examples](https://github.com/pyenv/pyenv/blob/master/COMMANDS.md)

### Poetry

Before installing any dependencies, it is recommended to create a Python virtual environment first.

#### Install

```bash
python3 -m pip install -U poetry
```

[More info](https://python-poetry.org/docs/#installation)

#### Usage

* Activate the virualenv run: ``poetry shell``
* Deactivate virtualenv: ``exit``
* Install all dependencies: ``poetry install``
* Install only production dependencies: ``poetry install --only main``

### Docker

#### Install

Install Docker using this [guide](https://docs.docker.com/engine/install/).

### Compose plugin

Install Compose plugin using this [guide](https://docs.docker.com/compose/install/linux/)

#### Post-installation steps (optional)

It is recommended to add Docker to the sudoers group to be able to execute Docker commands without sudo [more info](https://docs.docker.com/engine/install/linux-postinstall/).

### Kubectl

Learn how to install and configure ``kubectl`` with [this guide](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/)

## Deployment

### K8s files

```plaintext
kubernetes/
├── dev
│   ├── api
│   │   ├── autoscaler.yml
│   │   ├── deployment.yml
│   │   └── service.yml
│   ├── config.yml
│   ├── monitor
│   │   ├── deployment.yml
│   │   └── service.yml
│   ├── namespace.yml
│   ├── secret.yml
│   └── worker
│       ├── autoscaler.yml
│       └── deployment.yml
└── prod
    ├── api
    │   ├── autoscaler.yml
    │   ├── deployment.yml
    │   └── service.yml
    ├── config.yml
    ├── monitor
    │   ├── deployment.yml
    │   └── service.yml
    ├── namespace.yml
    ├── secret.yml
    └── worker
        ├── autoscaler.yml
        └── deployment.yml
```

To deploy the new service version, maintain multiple folders with all the needed K8s files:

- ``kubernetes/api``: K8s files for the code testing API
- ``kubernetes/worker``: K8s files for the code testing worker
- ``kubernetes/monitor``: K8s files for the code testing flower monitor

The common files that must be used before deploying those are stored in the root folder for every environment ``dev/prod``

### Manual

First, make sure you're in the correct cluster with this command:

```bash
kubectl config current-context
```

**IMPORTANT**: Use this command before applying any manifest because you may be deploying in the wrong cluster

You can deploy this service following these steps one by one. The files are duplicated for each environment ``dev/prod``

- API:
  - Deployment: ``kubectl apply -f kubernetes/api/<env>/deployment.yml``
  - Service: ``kubectl apply -f kubernetes/api/<env>/service.yml``
  - HPA: ``kubectl apply -f kubernetes/api/<env>/autoscaler.yml``
- Worker:
  - Deployment: ``kubectl apply -f kubernetes/worker/<env>/deployment.yml``
  - HPA: ``kubectl apply -f kubernetes/api/<env>/autoscaler.yml``
- Monitor:
  - Deployment: ``kubectl apply -f kubernetes/worker/<env>/deployment.yml``
  - Service: ``kubectl apply -f kubernetes/api/<env>/service.yml``
- Common:
  - Secrets: ``kubectl apply -f kubernetes/<env>/secret.yml``
  - ConfigMap: ``kubectl apply -f kubernetes/<env>/config.yml``
  - Namespace: ``kubectl apply -f kubernetes/<env>/namespace.yml``

* ``env=<dev/prod>``

**IMPORTANT**: If this is the first time deploying this, you need to create the common K8s objects first. For the worker autoscaler, use a special scaled object so that you must install [KEDA](https://keda.sh/) in your cluster

You can apply all of them with this command, but it can be error-prone:

```bash
for file in `find kubernetes/<env> -type f -name "*.yml"`; do kubectl apply -f $file; done
```

* ``env=<dev/prod>``

Then, restart the deployments with this command:

```bash
kubectl rollout restart deployment `grep -rnw 'kubernetes/<env>' -e 'deployment$' | grep deployment.yml | cut -d ":" -f 4 | sort -u` -n <namespace>
```

* ``namespace=<dev/prod>``

## Local development

### Makefile

There is a ``Makefile`` with the following recipes that may help in your local development process:

```plaintext
* clean                          Remove all build, test, coverage and Python artifacts
* clean-build                    Remove build artifacts
* clean-pyc                      Remove Python file artifacts
* clean-test                     Remove test and coverage artifacts
* lint                           Analyze code with flake8
* coverage                       Code coverage
* test                           Run tests with pytest
* requirements                   Install requirements (main only)
* requirements-dev               Install all requirements
* docker-build                   Build Docker image for the API service
* docker-run                     Run Docker image for the API service
* start                          Run the complete service stack from docker-compose
* stop                           Stop the complete local stack from docker-compose
```

### Local environment setup

If you have installed ``pyenv``, you can install a new interpreter with this:

```bash
pyenv global 3.11
```

If everything goes well, then you can create a virtualenv in your root project folder:

```bash
python3 -m venv env
```

Activate it and install the required dependencies:

```bash
. env/bin/activate
python3 -m pip install --upgrade pip poetry
python3 -m poetry install --no-root
```

Then you can test your local environment setup with some ``make`` recipes like this:

```bash
make test
```

Or this:

```bash
make coverage
```

If there is no error then you're ready to go.

## Challenge setup

### Add channels config

There are several config values that must be provided before executing this service:

#### Email

* CHANNEL_EMAIL_SUBJECT: the email subject
* CHANNEL_EMAIL_FROM: the sender address
* CHANNEL_EMAIL_TO: the receiver address
* CHANNEL_EMAIL_SERVER: STMP email server address. e.g: Gmail
* CHANNEL_EMAIL_PASSWORD: the email server username
* CHANNEL_EMAIL_PORT: the email server password

**IMPORTANT**: If you're using TLS for secure tunneling the connection you must provide the key/cert paths in the context manager (see ``app/infra/email/smtp.py``)

#### Slack

* CHANNEL_SLACK_TOKEN: Slack token
* CHANNEL_SLACK_ID: Slack channel identifier

### Set up local environment

Once you have installed all the prerequisites, to set up the challenge, you can do the following:

* Deploy local stack:

```bash
make start
```

Then you can see the API docs at ``http://0.0.0.0:5000/docs`` and test the endpoints. For the update/creation of new documents in the knowledge box, a celery worker is being used, but there is a flower monitor to see what is happening at ``http://0.0.0.0:5555``

### E2E tests

* Use the email channel and send a message

```bash
curl -X 'POST' \
  'http://0.0.0.0:5000/api/v1/webhook/' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "topic": "Pricing",
  "description": "This is a text example"
}'
```

* Access to ``http://0.0.0.0:5555``. In the tasks tab, you'll see something like this:

|                 Name                  |                 UUID                 |  State  |            args             | kwargs | Result |        Received        |         Started         | Runtime   |      Worker         |
|:-------------------------------------:|:------------------------------------:|:-------:|:---------------------------:|:------:|:------:|:----------------------:|:-----------------------:|:---------:|:-------------------:|
| app.task.webhook.task_send_webhook    | 378d91c2-8794-4a53-9650-2a3344a655c6 | Success | ('This is a text example',) |  {}    |  None  | 2023-12-12 21:21:36.337 | 2023-12-12 21:21:36.337 |   0.76    | celery@6cf5047dea94 |

* Use the Slack channel and send a message

```bash
curl -X 'POST' \
  'http://0.0.0.0:5000/api/v1/webhook/' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "topic": "Sales",
  "description": "This is a text example"
}'
```

* Access to ``http://0.0.0.0:5555``. In the tasks tab, you'll see something like this:

|                 Name                  |                 UUID                 |  State  |            args             | kwargs | Result |        Received        |         Started         | Runtime   |      Worker         |
|:-------------------------------------:|:------------------------------------:|:-------:|:---------------------------:|:------:|:------:|:----------------------:|:-----------------------:|:---------:|:-------------------:|
| app.task.webhook.task_send_webhook    | 378d91c2-8794-4a53-9650-2a3344a655c6 | Success | ('This is a text example',) |  {}    |  None  | 2023-12-12 21:21:36.337 | 2023-12-12 21:21:36.337 |   0.76    | celery@6cf5047dea94 |

## Challenge commentary

### How this app should be configured/deployed in production

This app is intended to be deployed in a Kubernetes cluster, but in order to do so, we have to take into account the following items:

* Use a managed Redis instance: If you deploy your databases in your cluster, you have to configure all the volume-related Kubernetes objects like volumes, persistent volume claims, backup cron jobs... If you have any problems with your cluster, you can lose data and will use node resources. So, the best practice is to purchase a Redis cluster from your cloud provider, like ElastiCache in AWS.
  * Configure the related resources for this database like RDS/S3 in AWS.
* Services: Separate each part into different Dockerfiles. This project deploys all the services (REST API, worker, and monitor) with the same image, but that is not efficient due to heavyweight dependencies like torch. Once you have your Dockerfiles separated, you can:
  * Use different resources for the worker and the REST API with their own Kubernetes services and related objects.
  * Create rules at the load balancer level (or put them behind a proxy like Nginx) that forward the requests to the correct services. In this case, just use the worker service to index documents and the REST API one for the others.
  * If you have your worker/REST services separated, you can scale them using different approaches. I think scaling task-wise with KEDA for the workers and using plain resource autoscaler for the REST API is the best approach because every service will need different scaling solutions.
  * Configure ``BACKEND_CORS_ORIGINS`` to only allow request with controlled origins.
  * Do not expose service Swagger UI settings the ``OPENAPI_URL`` environment variable to an empty string.
* Deploy a dedicated flower monitor instance: Install a flower monitor in a separate deployment in your cluster and configure all your workers to use the same broker so that you can monitor all the tasks in one place.
* Load tests: Use [Locust](https://locust.io/) to conduct some kind of load testing on your services to estimate the best values for the resources/limits configurations and what kind of resource (CPU/RAM/jobs) you want to monitor to fire up the HPA/ScaledObject for the REST/worker services.
* Cache your Docker images in production with the `imagePullPolicy` property so that if you roll out your services, you avoid pulling the same image twice.

### How do we know the app is healthy?

* There is a `health-check` endpoint that can be used for monitoring the service. Also, you can configure health checks in your LB like the [AWS LB controller](https://kubernetes-sigs.github.io/aws-load-balancer-controller/v2.1/guide/ingress/annotations/#health-check). If you're hosted in AWS, you can use CloudWatch alarms to fire some kind of alerts if your service is not working as expected or offline.
* If you want a more fine-grained health check, you can add a "readiness" check for the external resources like a GET request to the DB instance (if using) or other external services.

### What kind of alerts might be useful in production?

* Use CloudWatch (or some service like that) to monitor using health checks. If there is some service that fails, you can make a phone call with [Twilio](https://www.twilio.com/docs/voice/tutorials/how-to-make-outbound-phone-calls/python) to someone, send an email, a Telegram message, or any other kind of means you may need.
* Set up Sentry for unexpected errors: Make sure you have your Sentry instance outside your cluster so that if there is any kind of issue, you can monitor what's happening. You can use a [self-hosted](https://github.com/getsentry/self-hosted) solution on an AWS EC2 instance and add it to the FastAPI services like this:

```bash
pip install --upgrade 'sentry-sdk[fastapi]'
```

```python
import os

SENTRY_DSN: str | None = os.environ.get('SENTRY_DSN', None)
SENTRY_ENVIRONMENT: str | None = os.environ.get('SENTRY_ENVIRONMENT', None)

if SENTRY_DSN is not None and SENTRY_ENVIRONMENT is not None:
    import sentry_sdk
    sentry_sdk.init(
        dsn=SENTRY_DSN,
        environment=SENTRY_ENVIRONMENT,
        traces_sample_rate=1.0,  # You may change this to not log everything
    )
```

* Also, you can set up Sentry to create some kind of Slack/JIRA alerts to create automatic tickets to have one place to check the unexpected issues.
* Install the [Prometheus/Grafana](https://prometheus.io/docs/visualization/grafana/) stack with Helm in your cluster and add some kind of dashboards to see the resources usage.
* Use [Loki](https://github.com/grafana/loki) for distributed application logs.

### How do we add more channels to the service?

* Add the topic name in plain text in the service configuration ``app/core/config.py``
* Implement the new channel using the convention under the ``infra`` folder
* Include the use case logic and the channel object instance in ``app/domain/use_cases/webhook.py``

## CLI commands

### Add a new command

- Create a new file with the command name using underscores in ``app/core/commands`` folder.
- Write a ``Typer``command using ``@app.command()``, ``@measure`` and ``@run_async`` (this last one is only needed if your command uses async calls)
- Import the command group in ``manage.py``. e.g: ``from app.core.commands.users import app as user_commands``
- Add the new command in ``manage.py`` on a new line with ``app.add_typer(user_commands, name='users')``

## Swagger UI

If you have successfully built and run the project, you can check the API docs with [SwaggerUI](https://swagger.io/tools/swagger-ui/):

- ``/docs``
- ``/redoc``

## Code style

* This project follows the PEP8 coding style - [PEP8](https://www.python.org/dev/peps/pep-0008/)
* For the sake of convenience, there is an exception with the line length, extended to 120 characters. If this does not align with your code style standards, edit the ``setup.cfg`` file in the main project folder and remove the ``max-line-length`` line.

## License

This project is licensed under the MIT license - see the [LICENSE](LICENSE) file for details.

## Versioning

We use [SemVer](http://semver.org/) for versioning. The project is configured with [bump2version](https://pypi.org/project/bump2version/). When you bump a version for this project the tool changes the versioning for the ``pyproject.toml`` files and the Kubernetes for the prod environment. Also it's configured to push a new commit and tag with the version. Check the config in ``.bumpversion.cfg`` file.

## Acknowledgments

* Open source community
* [License chooser](https://choosealicense.com/)
* [Open Sourcing a Python Project the Right Way](https://jeffknupp.com/blog/2013/08/16/open-sourcing-a-python-project-the-right-way/)
* [Keep a Changelog](http://keepachangelog.com/en/1.0.0/)
