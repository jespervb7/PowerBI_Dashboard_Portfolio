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
| fab-test | One CLI that runs BPA, Fab Inspector, DAX and Playwright checks | No for local files; yes for `playwright`, which needs a service principal | Conditional: beta, so pin the version (PyPI package `cft-fab-test`) | [GitHub](https://github.com/clientfirsttech/fab-test) |
| Playwright | Open published reports in a browser and check that visuals render | Yes: tenant credentials | Conditional: needs a published report and a sign-in or embed token; [example templates](https://github.com/kerski/pbi-dataops-visual-error-testing) require at least PPU | [Playwright Docs](https://playwright.dev/docs/intro) |
| Report best practices (Microsoft guidance) | Design and performance checklist to base report rules on | No | Yes: as a pull request checklist; automate parts with Fab Inspector or `pbir-utils` | [Microsoft Learn](https://learn.microsoft.com/power-bi/guidance/power-bi-optimization#optimizing-visualizations) |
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

# Scenarios

Both scenarios use the same idea: **general** rules apply to every dashboard,
and **local** rules change one setting for a single dashboard. The files and
settings below are examples; they haven't been added to the repo.

| Scenario | General rules | Local rules | Combined by |
| --- | --- | --- | --- |
| Model rules | `bpa-rules.json` in the repo root | Annotation in the model's `model.tmdl` | Tabular Editor |
| Report rules | `pbir-rules.yaml` in the repo root | `<Name>.pbir-rules.yaml` next to the report | A merge step you add |

## Scenario 1: general and local model rules

Uses the Best Practice Analyzer (BPA) in Tabular Editor 2.

**General setting: hidden foreign keys become mandatory.** Start from
Microsoft's rule set and raise `HIDE_FOREIGN_KEYS` from severity 2 (warning) to
3 (error). Run once from the repo root and commit the result:

```bash
curl -sL https://raw.githubusercontent.com/microsoft/Analysis-Services/master/BestPracticeRules/BPARules.json |
  jq 'map(if .ID == "HIDE_FOREIGN_KEYS" then .Severity = 3 else . end)' > bpa-rules.json
```

**Local setting: allow lowercase names in Dead By Daylight.** Its tables are
named `games`, `item_type` and so on, which breaks
`FIRST_LETTER_OF_OBJECTS_MUST_BE_CAPITALIZED`. Ignore that rule for this model
only, by adding one line next to the other annotations in `model.tmdl`:

```tmdl
annotation BestPracticeAnalyzer_IgnoreRules = {"RuleIDs":["FIRST_LETTER_OF_OBJECTS_MUST_BE_CAPITALIZED"]}
```

You can also set this in Tabular Editor with **Ignore rule**.

**Run it** on Windows, from the repo root in PowerShell:

```powershell
$model = "src/Managed models/Dead By Daylight.SemanticModel/definition"
$p = Start-Process TabularEditor.exe -Wait -NoNewWindow -PassThru `
  -ArgumentList "`"$model`" -A bpa-rules.json -G"
exit $p.ExitCode
```

**Expected result**

- The run fails: `items.item_type_id` is a visible foreign key.
- There are no messages about lowercase names for this model. Other models still
  get them.

**Good to know**

- Severity 3 or higher fails the run, 2 is a warning and 1 is only logged.
- To change a rule locally instead of ignoring it, define a rule with the same
  ID in the model. On the command line, the model's version wins.
- Use `-A`, not `-AX`: `-AX` skips rules defined in the model.

## Scenario 2: general and local report rules

Uses `pbir-utils`.

**General setting: at most 15 visuals per page** (the default is 20). In
`pbir-rules.yaml` in the repo root:

```yaml
definitions:
  reduce_visuals_on_page:
    params:
      max_visuals: 15
```

**Local setting: default page names are an error in Dead By Daylight** (the
default is a warning). In
`src/Managed models/Dead By Daylight.pbir-rules.yaml`:

```yaml
definitions:
  explicit_page_names:
    severity: error
```

**Merge and run.** `pbir-utils` loads only one rules file. If it finds one in
the current folder, it ignores the one in the report folder without a message.
So merge them first, using [yq v4](https://github.com/mikefarah/yq):

```bash
name="src/Managed models/Dead By Daylight"
yq eval-all '. as $item ireduce ({}; . * $item)' \
  pbir-rules.yaml "$name.pbir-rules.yaml" > merged-rules.yaml
uvx pbir-utils validate "$name.Report" \
  --source rules --rules-config merged-rules.yaml --strict
```

**Expected result**

- The run fails with exit code 1, because the page is still called `Page 1`.
- With only the general file, the same page gives a warning and the run passes.

**Good to know**

- `--strict` fails on errors only, unless `fail_on_warning: true` is set.
- In `pbir-utils` 2.5.2, raising a built-in rule from `info` to `warning` has
  no effect. Use `error`, or change `params`.
- Lists are replaced when merged, not combined. Watch out for `include` and
  `exclude`.
- Don't commit `merged-rules.yaml`; it is generated on each run.

## How the scenarios were checked

- **Scenario 1:** the `jq` command was run. The Tabular Editor run was not, as
  it needs Windows; its behaviour comes from the documentation and source code.
- **Scenario 2:** run on a copy of the Dead By Daylight report with
  `pbir-utils` 2.5.2 and yq v4, with the results shown above.

# Todo

- [ ] **Timeline chart: PBIP and CI/CD maturity**
  - Show when PBIP, TMDL and PBIR were introduced, in preview and in general
    availability.
  - Plot when the main tools appeared: pbi-tools, Tabular Editor CLI, Fabric
    Git integration, PBI Inspector and `fabric-cicd`.
  - Explain what each step made possible, from manual PBIX publishing to
    automated validation and deployment.
  - Add a source for every date.
- [ ] **Diagrams: shared GitHub Actions repo**
  - Goal: manage all validations in one central place, as the standard way of
    working.
  - Overview diagram: the central repo with reusable workflows and general
    rules, and the dashboard repos that call it.
  - Flow diagram: pull request → central workflow → merge general and local
    rules → validate model and report → result on the pull request.
  - Decide first: how dashboard repos pin a version, who approves rule changes,
    and which rules a dashboard may override.
