# Week 18: Robot cybersecurity

*Lock it down* · Robot security

Robots move in the real world, so an attacker can cause physical harm. Security is now part of robotics job descriptions, and few candidates can show it.

**Done when:** Before-and-after attack video, threat model and security checks in CI

## Days

| Day | Task | Time |
| --- | --- | --- |
| 1 | [Security: threat modelling a robot](d1-security-threat-modelling-a-robot/) | 3 h |
| 2 | [Security: attack your own robot + paper](d2-security-attack-your-own-robot-paper/) | 3 h |
| 3 | [Security: SROS2 keystores, enclaves and access control](d3-security-sros2-keystores-enclaves-and-ac/) | 3 h |
| 4 | [Security: supply chain and secrets](d4-security-supply-chain-and-secrets/) | 3 h |
| 5 | [Project: secure P1](d5-project-secure-p1/) | 5 h |
| 6 | [Weekly review and scorecard](d6-weekly-review-and-scorecard/) | 1 h |
| 7 | [Security: checkpoint](d7-security-checkpoint/) | 3 h |

## Resources

**Core: do these**
- [ROS 2 security tutorials (SROS2, keystores, enclaves)](https://docs.ros.org/en/jazzy/Tutorials/Advanced/Security/Introducing-ros2-security.html)
- [Robot Security Framework (RSF) paper](https://arxiv.org/abs/1806.04042)

**Reference: read the chapter a task names**
- [ROS 2 security deployment guidelines](https://docs.ros.org/en/jazzy/Tutorials/Advanced/Security/Deployment-Guidelines.html)
- [Robot Vulnerability Database (RVD) paper](https://arxiv.org/abs/1912.11299)
- [OWASP threat modelling](https://owasp.org/www-community/Threat_Modeling)

**Optional: only if you're ahead**
- [GitHub Dependabot and secret scanning](https://docs.github.com/en/code-security)

**Paper of the week:** [Mayoral-Vilches et al. 2022, SROS2: Usable Cyber Security Tools for ROS 2](https://arxiv.org/abs/2208.02615)

## Spend, skim, skip

- **Spend time on:** Threat modelling and SROS2 access control
- **Skim:** Cryptography internals
- **Skip:** Attacking any system you don't own (only ever test your own robot)

## You'll be able to

Threat-model a robot, show a real attack on an insecure ROS 2 graph, lock it down with SROS2, and secure your supply chain
