# Publishing to GitHub

The folder is already a self-contained repository layout. The commands below create the local commit and the GitHub remote.

## 1. Set your Git identity

```bash
cd portable-3d-laser-scanner
git config user.name  "Syed Ahmed Zulfiqar"
git config user.email "you@example.com"
```

Use the email associated with your GitHub account so the commit is attributed correctly.

## 2. Initialise and commit

```bash
git init
git add -A
git commit -m "Initial commit: portable 3D laser scanner with RGB fusion"
```

## 3. Create the remote

With the GitHub CLI:

```bash
gh auth login
gh repo create portable-3d-laser-scanner \
  --public \
  --source=. \
  --remote=origin \
  --description "Portable 3D laser scanner with RGB fusion — ROS 2, Gazebo Harmonic, Open3D, and Revit scan-to-BIM. NED University FYDP 2026." \
  --push
```

Or manually:

```bash
git remote add origin git@github.com:<your-username>/portable-3d-laser-scanner.git
git branch -M main
git push -u origin main
```

## 4. Recommended repository settings

**About / description**

> Portable 3D laser scanner with RGB fusion — ROS 2, Gazebo Harmonic, Open3D, and Revit scan-to-BIM. NED University FYDP 2026.

**Topics**

```
3d-scanning lidar point-cloud ros2 gazebo gazebo-harmonic open3d
scan-to-bim revit arduino rplidar rgb-fusion robotics
```

**Social preview**

Use `results/figures/comparisons/sim-vs-real-pointcloud.png` or the hardware photo `results/figures/system/hardware-assembly.jpg`. GitHub recommends 1280×640; crop to that ratio.

**Releases**

Tag the thesis submission:

```bash
git tag -a v1.0.0 -m "FYDP thesis submission"
git push origin v1.0.0
```

Attach the thesis PDF to the release if you want it downloadable without bloating the repository.

## 5. Optional: GitHub Pages

The markdown in `docs/` can be published with a static site generator (MkDocs Material, Jekyll, or Docusaurus). A minimal MkDocs setup:

```bash
pip install mkdocs-material
mkdocs new .
```

Then add `docs/` pages to `mkdocs.yml` and deploy with `mkdocs gh-deploy`.

## 6. Optional: CI

A small workflow can lint Python and validate the xacro:

```yaml
name: checks
on: [push, pull_request]
jobs:
  python:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: pip install ruff
      - run: ruff check reconstruction ros2_ws
```

Keep Open3D and Gazebo out of CI unless you need full integration tests; they are heavy.

## 7. Before publishing

- [ ] Replace `<your-username>` placeholders in `CITATION.cff` and `LICENSE-docs` if you add a repository URL.
- [ ] Confirm you have permission to publish the thesis figures (they are credited to the authors; the thesis is © NED University).
- [ ] Do **not** commit student ID scans, passports, transcripts, or other personal documents from the parent folder.
- [ ] Do not commit large point-cloud datasets; link them from a release or an external archive.
- [ ] Check that no absolute paths (e.g., `/home/<user>/...`) remain in scripts or docs.
