"""Update documentation for CI.

Read YAML files from workflows from ".github/workflows",
make sure they have a top comment (whose ends is specified by SEPARATOR),
take the comment and inject into a jinja template
to generate a .rst page for the documentation.
"""

from pathlib import Path

from jinja2 import Template

doc_dir = Path(__file__).parent
root_dir = doc_dir.parent
workflows_dir = root_dir / ".github" / "workflows"
template_file_path = doc_dir / "ci.jinja"
output_file_path = doc_dir / "ci.rst"

# Marker that indicates the end of the top comment block in a workflow file.
SEPARATOR = "#####"


def main():
    """Generate the CI documentation page from workflow file comments."""
    template = Template(template_file_path.read_text(encoding="utf-8"))

    workflows = []
    # Iterate over the workflow files in a deterministic (sorted) order
    # so that the generated documentation is reproducible.
    for workflow_file in sorted(workflows_dir.glob("*.yml")):
        content = workflow_file.read_text(encoding="utf-8")

        # Skip files that do not contain the expected separator,
        # instead of failing on them.
        if SEPARATOR not in content:
            continue

        top_comment, _ = content.split(SEPARATOR, 1)

        # Strip the leading "# " from each comment line.
        description_lines = []
        for line in top_comment.splitlines():
            stripped = line.lstrip()
            if stripped.startswith("#"):
                description_lines.append(stripped[1:].lstrip())

        workflows.append(
            {
                "name": workflow_file.name,
                "description": "\n".join(description_lines).strip(),
            }
        )

    rendered = template.render(workflows=workflows)
    output_file_path.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
