# Versioning and releases

MCDatagenPy uses a six-component version format:

```text
<Minecraft major>.<Minecraft minor>.<Minecraft patch>.<project major>.<project minor>.<project patch>
```

For example, `1.21.1.0.1.0` means Minecraft 1.21.1 and MCDatagenPy 0.1.0.

The repository's `VERSION` file is the version source used by the package build. Keep it synchronized with the intended Minecraft compatibility target and project release number.

## Workflows

- **Validate** runs automatically for pushes and pull requests. It tests Python 3.11, 3.12, and 3.13, runs pytest, builds source/wheel distributions, and checks distribution metadata.
- **Build wheel** is manually dispatched and stores the wheel as a workflow artifact.
- **Publish to PyPI** is manually dispatched and uses PyPI Trusted Publishing.

Publishing is intentionally not triggered automatically by every push. Create and verify a release deliberately before running the publish workflow.
