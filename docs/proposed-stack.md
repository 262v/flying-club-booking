# Proposed tech stack

This is a starting proposal for Stage 2: Design, not a final decision. It
has to meet the constraints in `intent/0001-aircraft-booking-mvp.md`: Python, containers, AWS
first with a possible move to Google Cloud later, and hosting at no more
than $5 a month.

| Layer | Choice | Why it's low cost |
|---|---|---|
| Frontend | Vite + React + TypeScript, TanStack Router and TanStack Query, Tailwind, shadcn/ui, FullCalendar, built as a static SPA and served from S3 + CloudFront | No servers; CloudFront's free allowance covers far more traffic than a club will generate |
| API | FastAPI (Python) on Lambda as a container image using the Lambda Web Adapter, behind a Lambda Function URL or API Gateway HTTP API | Pay per request, and the monthly Lambda free allowance covers club usage |
| Database | PostgreSQL on Neon's free tier (runs in AWS regions), with SQLAlchemy and Alembic migrations | Free tier scales to zero; avoids paying for RDS around the clock |
| Auth | Amazon Cognito with groups for member, instructor, and admin | Free for a club-sized number of monthly users |
| Containers | Docker, docker-compose for local dev (API + Postgres), images stored in ECR | ECR storage for a few small images costs pennies |
| Cloud / IaC | Terraform, with state in an S3 bucket using native lockfile locking | Pennies for state storage; no DynamoDB lock table needed |
| CI/CD | GitHub Actions deploying through OIDC (no stored AWS keys), with PR previews for the frontend | Free for public repos |
| Testing | pytest with a Postgres service container in CI, Vitest for components, Playwright for end-to-end booking flows | Runs entirely in GitHub Actions |
| Integrations | Email via SES, iCal feed per member, METAR/TAF from aviationweather.gov | SES costs about a dime per thousand emails; weather data is free |
| Automation | EventBridge Scheduler triggering Lambda for reminders and maintenance-due alerts based on logged Hobbs time | Scheduler's free monthly allowance covers this easily |
| Secrets | SSM Parameter Store (standard parameters) | Free, unlike Secrets Manager, which charges per secret |
| Observability | Sentry free plan, CloudWatch Logs with short retention | Both stay within free limits at this scale |
| Cost guardrail | AWS Budgets alert at $5 | Free |

## Points for Design to resolve

- **Portability:** Cognito, SES, EventBridge Scheduler, SSM Parameter Store
  and S3 + CloudFront are all AWS-only. Cognito is the hardest to move away
  from: you can't export password hashes from it, so moving to another
  provider would force every member to reset their password.
- **Roles:** The intent's roles are member, instructor and officer, and any
  officer can be an admin. The Cognito groups should match that.
- **Out of scope for the first version:** The intent puts weather and Hobbs
  time logging, along with the maintenance-due alerts that depend on Hobbs
  time, out of scope for now. They can stay in this proposal as later
  options.
