# Contributing

Pull requests are welcome, including documentation fixes, new examples and regression tests. Open your PR against `main` and describe what changed and how you tested it. If the change affects the agent's decisions, include a sample prompt and the expected behavior.

Run the commands below from the repository root with Python 3.9 or later. The validation and packaging scripts use only the standard library.

The Skills CLI installs everything in [`skills/deterministic-guardrails/`](skills/deterministic-guardrails). Keep examples, tests and project documentation outside that folder. A root-level `SKILL.md` would cause the CLI to install the whole repository. If you change the license, update both copies together.

## Validate changes

```sh
python3 -B -m unittest discover -s evals -v
```

The suite checks the skill metadata, documentation links, report formatting, task exports and release archives. The [validation workflow](.github/workflows/validate.yml) runs the suite and builds all three archives on pushes and pull requests.

For changes to how the agent interprets requirements or selects checks, follow the [evaluation protocol](evals/protocol.md). Use disposable copies of the sample projects. The automated tests verify how the helpers handle structured input. Evaluating the agent also requires observing the decisions it makes from a prompt.

## Check the published example

The [sample plan](examples/review.md) and [exported task](examples/G01.md) come from [the same input](examples/review.json). To preview the plan, pass that input to the renderer.

```sh
python3 -B skills/deterministic-guardrails/scripts/render_report.py < examples/review.json
```

If you change the example, keep the [README](README.md#from-guidance-to-a-300-line-lint-rule), [walkthrough](examples/walkthroughs.md) and sample output consistent. The release tests compare both Markdown files with fresh output.

## Build the archives

```sh
python3 -B tools/package.py
```

The packager writes three ZIP files to `dist/`.

| Archive | Contents |
| --- | --- |
| `deterministic-guardrails-v<version>.zip` | Installable skill with its references, scripts and license. |
| `deterministic-guardrails-v<version>-openai.zip` | OpenAI plugin with a root manifest, logo and the same skill under `skills/deterministic-guardrails/`. |
| `deterministic-guardrails-v<version>-source.zip` | Full source including documentation, examples, evaluations and packaging tools. |

When adding runtime files, update `RUNTIME` in the [package manifest](tools/package.py). The tests check that the installable folder and ZIP contain exactly those files. Run the tests from an extracted source archive to catch missing files.

## Publish a release

Maintainers handle releases. Before publishing, check that [SKILL.md](skills/deterministic-guardrails/SKILL.md) and [plugin.json](plugin.json) share the same name and version. The first release heading in the [changelog](CHANGELOG.md) must match that version.

- **[skills.sh](https://skills.sh/hector-jaraba/deterministic-guardrails)** uses the public GitHub repository. Verify the [installation command](README.md#install) from a clean project and check the listing after the directory refreshes.
- **[OpenAI Plugins](https://platform.openai.com/plugins)** requires a separate upload. Select the verified publisher and upload the `-openai.zip` archive. Review the listing and skill scans, submit for review and publish the approved version. For later releases, upload a new version of the same plugin. See the [submission guide](https://developers.openai.com/plugins/deploy/submission).
