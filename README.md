# OTIS — reference-faithful 3D reconstruction

## Interactive website

The React / Vite experience is in [`website/`](website/README.md). Run `cd website && npm run dev`. Four scenes share one OTIS model, with six animated raycast regions, camera orbit, all ten clips, story reactions, optional sound and session-only counters.

The real model loads from `website/public/models/OTIS_actions.glb`; keep its companion `.bin` file beside it. Set verified launch details in `website/src/data/tokenConfig.js`. Model/playback/raycast tests and production compilation pass. Browser QA and publication remain blocked by this environment’s socket / DNS restrictions. The main disk is almost full, so the final build and installed dependencies use temporary storage; see the website README.


This project contains the five original reference images, MCP setup, and an editable reconstruction in progress. It does not contain a completed, likeness-approved model.

**19 October 2026, latest revision:** The face has recessed eyes, heavier brows, a closed drooping mouth, irregular forehead folds and variable polygon sizes. [Milestone 12](output/milestones/OTIS_12_lower_brows.blend) lowers the eyebrows and under-eye wrinkles from milestone 11 and passes mesh checks. [Updated front preview](output/renders/lower-brows-front.png). Likeness remains approximate; see [current progress](output/PROGRESS.md).

Start with [the Arch Linux setup guide](OTIS-ARCH-LINUX-MCP-SETUP.md). Use your existing MCP-capable agent; a second AI extension is unnecessary.

1. Install Blender and uv, then enable the Blender add-on.
2. Register MCP with the agent you actually use. VS Code uses [.vscode/mcp.json](.vscode/mcp.json); Codex has its own configuration, explained in the guide.
3. Run [the connection test](prompts/01-CONNECTION-TEST.md).
4. After the test succeeds, run [the reconstruction prompt](prompts/02-OTIS-RECONSTRUCTION.md).

The current upstream package name is `mcp-for-blender`; this starter uses it for new installations. The original `glatinone/blender-mcp` link is a fork. See [the maintained upstream project](https://github.com/ahujasid/mcp-for-blender).

## References

All five images were opened and visually identified. Copies under `references/` preserve their original bytes. [The image mapping and hashes](references/README.md) document their provenance. Do not regenerate, retouch, crop, or replace these source images.

## Historical setup checks — superseded by the revision above

| Check | Result |
| --- | --- |
| Operating system | Arch Linux |
| Editor package | Microsoft VS Code (`visual-studio-code-bin` 1.128.0-1) |
| `blender` | Not found on PATH; `pacman -Q blender` reports `error: package 'blender' was not found` |
| `uv`, `uvx` | Installed at `/usr/bin/uv` and `/usr/bin/uvx`, version 0.13.1 |
| Blender MCP tools in this agent session | Unavailable |
| Codex Blender registration | Absent from `~/.codex/config.toml`; no project `.codex/config.toml` exists |
| Listening socket on port 9876 | Unverified: `ss` reports `Cannot open netlink socket: Operation not permitted` |
| Original images | All five reopened and visually checked; checksums pass and reference copies match the original bytes |
| Scene inspection and test cube | Not run: no Blender MCP connection |
| Reconstruction, renders, export | Not started |

This session can write project files but cannot install system packages or write protected Codex settings. Installation and client registration must be completed locally before modeling can continue. A config file, a listening port, or a running server alone is not proof of scene access.

## Required deliverables after reconstruction

- `output/OTIS.blend`: editable Blender source.
- `output/OTIS.glb`: actual mesh geometry and compatible materials, exported only from `OTIS_MODEL`.
- `output/renders/front.png`, `side.png`, `three-quarter.png`, `top.png`, `back.png`.

These files are intentionally absent until created and verified in Blender. Keep incremental `.blend` milestones under `output/`. Likeness requires comparison against all five images; no pixel-perfect claim is made.
