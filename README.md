# Lab 7 – CI/CD with Jenkins and GitHub Actions

Sample Node.js app (`src/`) with tests, a build script, and a Dockerfile.

## GitHub Actions – `.github/workflows/ci-cd.yml`
Stages: test → build (Node 18/20 matrix, uploads `dist`) → Docker image push to GHCR → deploy staging → deploy production.
- Push to `main` runs everything; PRs run test/build only.
- Create `staging` and `production` environments in repo Settings; add required reviewers to `production` for manual approval.
- Replace the placeholder `echo` deploy steps with real commands (ssh, kubectl, etc.).

## Jenkins – `Jenkinsfile`
Stages: Checkout → Test → Build (archive) → Docker build & push → Deploy staging (with health check) → manual approval → Deploy production.
Setup:
1. Install plugins: Pipeline, NodeJS, Docker Pipeline.
2. Add a NodeJS tool named `node20`.
3. Add Docker Hub credentials with ID `dockerhub-credentials`; set `REGISTRY` in the Jenkinsfile.
4. Create a Multibranch Pipeline pointing at the repo (the agent needs Docker and curl).

## Local run
```
npm test
npm run build
docker build -t lab7-cicd-app . && docker run -p 3000:3000 lab7-cicd-app
```

