<!--
  Vinit Jangir · GitHub profile
  Every visual on this page is an SVG stored in this repo. Stats and the open-source table
  are refreshed daily by .github/workflows/profile.yml (scripts/update_profile.py).
-->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/header-light.svg" />
  <img src="assets/header-dark.svg" width="100%" alt="Vinit Jangir · Backend & Full-Stack Engineer" />
</picture>

<p align="center">
  <a href="https://vinitjangir.pages.dev/"><img src="https://img.shields.io/badge/portfolio-vinitjangir.pages.dev-FFC857?style=flat-square&labelColor=161B22" /></a>
  <a href="https://linkedin.com/in/vinitjangir"><img src="https://img.shields.io/badge/linkedin-vinitjangir-0A66C2?style=flat-square&logo=linkedin&logoColor=white&labelColor=161B22" /></a>
  <a href="mailto:vinitjangirr@gmail.com"><img src="https://img.shields.io/badge/email-vinitjangirr%40gmail.com-FF5A5F?style=flat-square&logo=gmail&logoColor=white&labelColor=161B22" /></a>
  <a href="https://visionexam.xyz"><img src="https://img.shields.io/badge/building-VISION-3FB950?style=flat-square&labelColor=161B22" /></a>
</p>

### `01` &nbsp;whoami

I build **backends that stay up under load**: queues, real-time sockets, caches and the boring parts that keep them reliable. Right now that is **[VISION](https://visionexam.xyz)**, an exam and AI proctoring platform I founded, which has run exams for **500+ students**.

| | |
|:--|:--|
| 🛡️ **Founder** | VISION: lockdown exam browser, live proctoring, sandboxed code grading |
| 🏆 **Smart India Hackathon '26** | Grand Finalist with *Drishti*, a cybercrime radar for MHA (I4C) |
| 🌱 **Open source** | Merged PRs in `pgmpy` and `p5.js` (live list below) |
| 🧠 **Problem solving** | 200+ DSA problems on LeetCode and CodeChef |
| 🎯 **Looking for** | SDE · Backend · Full-Stack internships |

### `02` &nbsp;flagship: VISION

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/vision-architecture-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/vision-architecture-light.svg" />
  <img src="assets/vision-architecture-dark.svg" width="100%" alt="VISION architecture: clients, Express API, Socket.IO, BullMQ workers, MongoDB, Redis" />
</picture>

<sub>A C# lockdown browser and a React web app talk to an Express API and a Socket.IO layer that scales out through a Redis adapter. Slow work, like grading untrusted code inside <code>isolated-vm</code>, goes to BullMQ workers so requests stay fast. Live at <a href="https://visionexam.xyz">visionexam.xyz</a>.</sub>

### `03` &nbsp;more work

<table>
  <tr>
    <td width="33%" valign="top">
      <b><a href="https://github.com/codervinitjangir/sahayak">Sahayak</a></b><br>
      <sub><code>FastAPI</code> <code>PostGIS</code> <code>Redis</code></sub><br><br>
      Real-time roadside assistance dispatch. Ranks nearby helpers with PostGIS geospatial queries and tests new ranking logic in <b>shadow mode</b> before it goes live.
    </td>
    <td width="33%" valign="top">
      <b><a href="https://github.com/project-drishti-sih26/project-drishti">Drishti</a></b> · <sub>SIH '26 finale</sub><br>
      <sub><code>Python</code> <code>LightGBM</code> <code>SHAP</code> <code>H3</code></sub><br><br>
      Flags mule bank accounts used in cybercrime. LightGBM scores each account and <b>SHAP</b> shows investigators why it was flagged.
    </td>
    <td width="33%" valign="top">
      <b><a href="https://github.com/codervinitjangir/AgenticFlow">AgenticFlow</a></b><br>
      <sub><code>Python</code> <code>LLM agents</code> <code>RAG</code></sub><br><br>
      Multi-agent workflow orchestrator. Resolves task dependencies between agents and gives them shared <b>RAG memory</b>.
    </td>
  </tr>
</table>

### `04` &nbsp;how I build

- **Keep the request path short.** Anything slow goes to a queue and a worker, never the API thread.
- **Measure before switching.** New logic runs in shadow mode next to the old one until the numbers agree.
- **Never trust user code.** Submissions run in a sandbox with limits, not in the main process.
- **Explain the model.** A risk score is useless to an investigator without the reason behind it.
- **Watch production.** Errors go to Sentry and metrics go to Prometheus, so problems show up before users report them.

### `05` &nbsp;open source

<!-- OSS:START -->
| status | project | pull request | date |
|:--|:--|:--|:--|
| ✅ merged | [`pgmpy/pgmpy`](https://github.com/pgmpy/pgmpy) | [\[ENH\] Add \_\_repr\_\_ and \_\_str\_\_ methods for ExpertKnowledge class](https://github.com/pgmpy/pgmpy/pull/3114) | Mar 2026 |
| ✅ merged | [`pgmpy/pgmpy`](https://github.com/pgmpy/pgmpy) | [docs: fix StructureScore docstring example (#2757)](https://github.com/pgmpy/pgmpy/pull/2769) | Mar 2026 |
| ✅ merged | [`pgmpy/pgmpy`](https://github.com/pgmpy/pgmpy) | [\[ENH\] Fix failing doctests in pgmpy/base/DAG.py (#2836)](https://github.com/pgmpy/pgmpy/pull/2840) | Mar 2026 |
| ✅ merged | [`pgmpy/pgmpy`](https://github.com/pgmpy/pgmpy) | [fix: return None for inplace operations in role mixins (#2853)](https://github.com/pgmpy/pgmpy/pull/2862) | Mar 2026 |
| ✅ merged | [`processing/p5.js`](https://github.com/processing/p5.js) | [docs: remove deprecated beginGeometry() and endGeometry() references](https://github.com/processing/p5.js/pull/8642) | Mar 2026 |
| 🟡 in review | [`ossf/oss-crs`](https://github.com/ossf/oss-crs) | [fix(import): show a clear error for truncated or invalid bundles](https://github.com/ossf/oss-crs/pull/588) | Dec 2026 |
| 🟡 in review | [`pgmpy/pgmpy`](https://github.com/pgmpy/pgmpy) | [\[ENH\] Fix seed handling in DiscreteBayesianNetwork.get\_random\_cpds](https://github.com/pgmpy/pgmpy/pull/3105) | Mar 2026 |
| 🟡 in review | [`openml/openml-python`](https://github.com/openml/openml-python) | [\[MNT\] Fix race condition in OpenMLSplit tests during parallel execution #1641](https://github.com/openml/openml-python/pull/1694) | Mar 2026 |
<!-- OSS:END -->

### `06` &nbsp;stack

| | |
|:--|:--|
| **languages** | <img src="assets/stack/languages.svg" height="40" alt="Python, JavaScript, TypeScript, Go, C++" /> |
| **backend & data** | <img src="assets/stack/backend.svg" height="40" alt="Node.js, Express, FastAPI, MongoDB, PostgreSQL, Redis, Supabase" /> |
| **frontend** | <img src="assets/stack/frontend.svg" height="40" alt="React, Vite, Tailwind, HTML, CSS" /> |
| **tools & deploy** | <img src="assets/stack/tools.svg" height="40" alt="Git, GitHub, Docker, Linux, Cloudflare, Vercel, Postman" /> |

### `07` &nbsp;telemetry

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/generated/stats-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/generated/stats-light.svg" />
  <img src="assets/generated/stats-dark.svg" width="100%" alt="GitHub activity stats" />
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/codervinitjangir/codervinitjangir/output/github-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/codervinitjangir/codervinitjangir/output/github-snake.svg" />
  <img src="https://raw.githubusercontent.com/codervinitjangir/codervinitjangir/output/github-snake-dark.svg" width="100%" alt="Contribution graph eaten by a snake" />
</picture>

<sub>This page has no third-party stats servers, so it doesn't break when they go down. Every graphic is an SVG in this repo, and a <a href=".github/workflows/profile.yml">daily GitHub Action</a> refreshes the numbers and the open-source table.</sub>
