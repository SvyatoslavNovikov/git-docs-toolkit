"""Report file and registry issues using the existing product linter."""
import docs_lint as lint


def diagnostic(root, path):
    if path.suffix != ".md" or {"_templates", "_catalogs"}.intersection(path.parts):
        return ""
    spaces = [root / "docs" / p for p in ("requirements", "tests")]
    space = next((p for p in spaces if path.is_relative_to(p)), None)
    if not space:
        return ""
    if lint.yaml is None:
        raise RuntimeError("PyYAML missing")
    lint.ROOT = root
    issues = [i.render() for i in lint.Linter().run()
              if i.path.resolve() in (path, space / "_registry.md")]
    if len(issues) > 20:
        issues = issues[:20] + [f"… ещё {len(issues) - 20}"]
    return "\n".join(issues)
