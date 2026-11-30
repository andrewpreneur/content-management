# Anthropic skills (vendored)

- Source: https://github.com/anthropics/skills · commit `e4bb5d960d87126ff3b3a8af1a104b7db67560ba`
- License: Apache-2.0, per skill (each folder keeps its `LICENSE.txt`). `doc-coauthoring` has no license file in the repo, so it is NOT copied.
- **One line:** Anthropic's public Agent Skills: documents (docx, pdf, pptx, xlsx), frontend-design, canvas-design, algorithmic-art, theme-factory, brand-guidelines, mcp-builder, skill-creator, webapp-testing, web-artifacts-builder, slack-gif-creator, internal-comms, claude-api, academy-guide, discernment-nudge.
- 18 skills copied as-is. To make them default in the platform, the main session links the wanted folders into the agent image's `.claude/skills/` (not done here: that changes how agents run).
