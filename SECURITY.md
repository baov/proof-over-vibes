# Security policy

## Supported version

Fixes go into the [latest release](https://github.com/baov/proof-over-vibes/releases/latest) only. Update before you report.

## Report a vulnerability

Report it privately through [GitHub's private vulnerability reporting](https://github.com/baov/proof-over-vibes/security/advisories/new), never in a public issue. Say which version you use, how to reproduce the problem, and what an attacker gains from it.

## In scope

- **`install.sh`:** writing or deleting a file outside the folders it manages, or running code it should not.
- **Skills and roles:** an instruction in this repository that makes an agent leak data, run a dangerous command, or skip a confirmation it owes the user.
- **Scripts shipped with the skills, and `tools/`:** the local server of `tools/office` included.

## Known limits

- **Prompt injection is narrowed, not closed.** Skills and roles treat what they read as data, but a prompt rule is not a technical restriction. Your agent's permissions and sandbox remain the real barrier. A way around the rule is still worth reporting.
- **`examples/` holds sample projects, not software to deploy.** An outdated development dependency there can go in a public issue.
