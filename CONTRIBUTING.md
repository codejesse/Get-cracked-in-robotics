# Working in this repo

- **Branches:** `wNN-dN-<name>`, e.g. `w03-d2-jesse`. One branch per day.
- **Folders:** only write inside `weeks/<week>/<day>/<your-name>/` (and `papers/<your-name>.md`). Never edit files that start with the GENERATED marker; change `curriculum/curriculum.json` instead.
- **Pull requests:** small, one day each. The other person reviews within 24 hours. Use the PR template.
- **Python:** put tests in `test_*.py` next to your code; CI runs `pytest` on every push.
- **C / C++:** give each project a `CMakeLists.txt`; CI builds every one it finds.
- **Commits:** present tense, what changed: `Add EKF predict step`.
