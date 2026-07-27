# Run the Data Trust Control Tower in Docker

## Local run

From the repository root:

```bash
docker build -t data-trust-control-tower:local .
docker run --rm -v "$(pwd)/outputs:/app/outputs" data-trust-control-tower:local
```

On Windows PowerShell, use:

```powershell
docker build -t data-trust-control-tower:local .
docker run --rm -v "${PWD}/outputs:/app/outputs" data-trust-control-tower:local
```

The container runs the complete pipeline and writes the generated CSV, JSON,
and agent trace artifacts into `outputs/`.

## Docker Compose

```bash
docker compose up --build
```

## GitHub Container Registry

The `Publish Data Trust Container` workflow runs tests, builds the image, and
publishes it to:

```text
ghcr.io/yaswanth2512/data_trust_control_tower_agentic_customer360:latest
```

The workflow uses the repository-provided `GITHUB_TOKEN`; no personal access
token needs to be stored in the repository. After the first publish, open the
package settings in GitHub and set the package visibility deliberately.

## Pull and run the published image

```bash
docker pull ghcr.io/yaswanth2512/data_trust_control_tower_agentic_customer360:latest
docker run --rm -v "$(pwd)/outputs:/app/outputs" ghcr.io/yaswanth2512/data_trust_control_tower_agentic_customer360:latest
```
