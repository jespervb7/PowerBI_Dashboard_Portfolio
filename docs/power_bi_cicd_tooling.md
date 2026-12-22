# Power BI CI/CD tooling

**Start with validation, then deployment.** GitHub Actions with Fab Inspector
and Tabular Editor can check this repo without access to a Power BI tenant.
For deployment, `fabric-cicd` is the best fit, but it needs approval first.

Last reviewed: 2026-12-22. The list covers the main Microsoft and community
tools; it can't be guaranteed exhaustive.

## How to read the table

The two assessment columns are proposals, not decisions already made by an
architect. Adjust them to your organisation's policy.

- **Needs architecture approval** is *Yes* if the tool does at least one of:
  - deploys or changes content in a Power BI/Fabric tenant
  - needs a service principal, tenant setting or stored credential
  - needs paid capacity (Fabric, Premium or Premium Per User)
  - adds a new platform, or has licence terms that need review
- **Implementable** is judged against this repo (GitHub, PBIP with TMDL and
  PBIR):
  - *Yes*: can be set up now with what is in the repo
  - *Conditional*: works once the stated requirement is met
  - *No*: doesn't fit the current setup

The tenant's licence type isn't recorded in this repo, so anything that
depends on it is marked *Conditional*.

## Tooling

| Tool | CI/CD role | Needs architecture approval | Implementable | Documentation |
| --- | --- | --- | --- | --- |
| Power BI Project (PBIP) | Text-based source format | No | Yes: already in use | [Microsoft Learn](https://learn.microsoft.com/power-bi/developer/projects/projects-overview) |
| GitHub Actions | Pipeline runner | No for validation; yes once it holds tenant credentials | Yes: repo is on GitHub | [GitHub Docs](https://docs.github.com/en/actions) |
| Azure Pipelines (Azure DevOps) | Pipeline runner | Yes: new platform | Conditional: needs an Azure DevOps organisation | [Microsoft Learn](https://learn.microsoft.com/power-bi/developer/projects/projects-build-pipelines) |
| Fab Inspector (successor to PBI Inspector) | Validate reports with rules | No for local files | Yes: reads PBIR, outputs GitHub format, has a Docker image | [GitHub](https://github.com/NatVanG/fab-inspector) |
| Tabular Editor 2 CLI + Best Practice Analyzer | Validate models; deploy over XMLA | No for validation; yes for deployment | Yes for validation, on a Windows runner; deployment needs XMLA read-write | [Tabular Editor Docs](https://docs.tabulareditor.com/en/features/Command-line-Options.html) |
| Tabular Editor CLI (`te`) | Validate, test and deploy models | Yes: preview terms, account required | Conditional: limited preview, free until 2027-02-28 | [Tabular Editor Docs](https://docs.tabulareditor.com/en/features/te-cli/te-cli-cicd.html) |
| `pbir-cli` (pbir.tools) | Validate, edit and publish reports | Yes: custom non-commercial licence | Conditional: beta; PyPI lists Windows x64 and macOS arm64 only, so no Linux runner; licence must allow your use | [GitHub](https://github.com/maxanatsko/pbir.tools) |
| `pbir-utils` (report sanitizer) | Clean up reports (`sanitize`) and validate them with rules | No for local files | Yes: MIT-licensed Python package that reads PBIR; use `--dry-run` in CI so it doesn't change files | [PBIR Utils Docs](https://akhilannan.github.io/pbir-utils/ci_cd/) |
| fabric-cicd | Deploy PBIP from Git | Yes: service principal and tenant setting | Conditional: needs a workspace; test first on Pro without capacity | [Microsoft Learn](https://learn.microsoft.com/power-bi/developer/projects/projects-deploy-fabric-cicd) |
| Fabric CLI (`fab`) | Script deployment and item management | Yes: tenant credentials | Conditional: needs a workspace and sign-in | [Microsoft Learn](https://learn.microsoft.com/rest/api/fabric/articles/fabric-command-line-interface) |
| Fabric REST APIs | Custom deployment of item definitions | Yes: tenant credentials | Conditional: needs a workspace and custom code | [Microsoft Learn](https://learn.microsoft.com/rest/api/fabric/articles/item-management/item-management-overview) |
| Fabric Git integration | Sync a workspace with a branch | Yes: tenant settings and capacity | Conditional: needs Fabric, Premium or PPU; GitHub sync is off by default | [Microsoft Learn](https://learn.microsoft.com/fabric/cicd/git-integration/intro-to-git-integration) |
| Fabric deployment pipelines | Promote dev → test → prod | Yes: paid capacity | Conditional: needs Fabric, Premium or PPU workspaces | [Microsoft Learn](https://learn.microsoft.com/fabric/cicd/deployment-pipelines/intro-to-deployment-pipelines) |
| Power BI automation tools (Azure DevOps extension) | Drive deployment pipelines from Azure DevOps | Yes: new platform and paid capacity | No: requires Azure DevOps | [Microsoft Learn](https://learn.microsoft.com/fabric/cicd/deployment-pipelines/pipeline-automation#use-the-power-bi-automation-tools-extension) |
| Power BI REST APIs | Import PBIX, run deployment pipelines | Yes: tenant credentials | Conditional: can't publish model metadata such as TMDL | [Microsoft Learn](https://learn.microsoft.com/rest/api/power-bi/) |
| Power BI PowerShell (`MicrosoftPowerBIMgmt`) | Script the Power BI REST APIs | Yes: tenant credentials | Conditional: same limits as the REST APIs | [Microsoft Learn](https://learn.microsoft.com/powershell/power-bi/overview) |
| ALM Toolkit | Compare, merge and deploy models | No for file comparison; yes for deployment | Conditional: models only; deployment needs XMLA read-write | [GitHub](https://github.com/microsoft/Analysis-Services/tree/master/AlmToolkit) |
| Semantic Link Labs | Automate and check models from notebooks | Yes: Fabric capacity | Conditional: designed for Fabric notebooks | [Read the Docs](https://semantic-link-labs.readthedocs.io/en/stable/) |
| Terraform provider for Fabric | Provision workspaces and other infrastructure | Yes: changes the tenant | Conditional: needs tenant credentials; excessive for one workspace | [Terraform Registry](https://registry.terraform.io/providers/microsoft/fabric/latest/docs) |
| pbi-tools | Source control for PBIX files | No for local use; yes for deployment | Conditional: little benefit, as PBIP is already text-based | [pbi.tools](https://pbi.tools/cli/) |

XMLA read-write requires a Fabric, Premium, Premium Per User or Embedded
workspace, and an admin must enable it. See
[XMLA endpoint](https://learn.microsoft.com/fabric/enterprise/powerbi/service-premium-connect-tools).

## Suggested order

1. **Now, no approval expected:** run Fab Inspector and Tabular Editor 2 in
   GitHub Actions on each pull request.
2. **Request approval:** a service principal and a dev workspace for
   `fabric-cicd`.
3. **Only if capacity is available:** consider Fabric Git integration or
   deployment pipelines.
