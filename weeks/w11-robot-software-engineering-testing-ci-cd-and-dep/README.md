# Week 11: Robot software engineering: testing, CI/CD and deployment

*Ship it like a pro* · Robot software

Teams hire people whose code they can trust. Tests, CI, versioned data and reproducible builds are how you prove it.

**Done when:** P1 release: green CI, tests, Docker image and a rosbag

## Days

| Day | Task | Time |
| --- | --- | --- |
| 1 | [Testing ROS 2: unit tests](d1-testing-ros-2-unit-tests/) | 3 h |
| 2 | [Testing ROS 2: integration tests + reading](d2-testing-ros-2-integration-tests-reading/) | 3 h |
| 3 | [CI for ROS 2 with GitHub Actions](d3-ci-for-ros-2-with-github-actions/) | 3 h |
| 4 | [Data and releases: rosbags, Git LFS, Docker](d4-data-and-releases-rosbags-git-lfs-docker/) | 3 h |
| 5 | [Project: ship P1 properly](d5-project-ship-p1-properly/) | 5 h |
| 6 | [Weekly review and scorecard](d6-weekly-review-and-scorecard/) | 1 h |
| 7 | [Code review swap](d7-code-review-swap/) | 3 h |

## Resources

**Core: do these**
- [ROS 2 testing tutorials (gtest, pytest, launch_testing)](https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Testing/Testing-Main.html)
- [action-ros-ci (build and test ROS 2 in GitHub Actions)](https://github.com/ros-tooling/action-ros-ci)

**Reference: read the chapter a task names**
- [ROS 2: recording and playing back data (rosbag2)](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Recording-And-Playing-Back-Data/Recording-And-Playing-Back-Data.html)
- [Official ROS Docker images](https://hub.docker.com/_/ros)
- [Git LFS (large files like rosbags)](https://git-lfs.com/)
- [setup-ros GitHub Action](https://github.com/ros-tooling/setup-ros)

**Optional: only if you're ahead**
- [pre-commit hooks](https://pre-commit.com/)
- [GitHub Container Registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)

**Paper of the week:** [ROS 2 Developer Guide: quality practices (reading)](https://docs.ros.org/en/jazzy/The-ROS2-Project/Contributing/Developer-Guide.html)

## Spend, skim, skip

- **Spend time on:** Tests that catch real bugs, CI that runs on every push
- **Skim:** Release tooling like bloom
- **Skip:** Kubernetes and cloud robotics platforms

## You'll be able to

Write unit and integration tests for ROS 2, run them in GitHub Actions, version rosbags, and ship a Docker image and a tagged release
