# OTIS — Arch Linux, Blender and VS Code MCP setup

Prepared 18 October 2026. Documentation was checked; local Blender execution is still unverified. See [README.md](README.md) for observed machine status.

The goal is an editable reconstruction of the existing OTIS character from five original images. Preserve its identity, proportions, face and folds. Paid image-to-3D services, API keys, unrelated models, rigging, animation and website integration are outside this phase.

## 1. Install the prerequisites

Run these commands in your local Arch terminal:

```sh
sudo pacman -Syu --needed blender uv unzip git
blender --version
uv --version
uvx --version
command -v blender
command -v uvx
command -v code
```

[Blender](https://archlinux.org/packages/extra/x86_64/blender/) and [uv](https://archlinux.org/packages/extra/x86_64/uv/) are available in Arch's repositories. The MCP project documents Blender 3.0+ and Python 3.10+ as minimums; that is not a guarantee for every combination of Blender, Python and add-on releases.

Microsoft VS Code is already installed on the inspected machine. If setting up another machine without an editor, `sudo pacman -S --needed code` installs Arch Code-OSS. Its extension availability can differ from Microsoft's build. Use your existing MCP-capable agent. Python editor support is optional; Markdown and JSON editing are built in.

If uv is unavailable from your repositories, use [Astral's documented installer](https://docs.astral.sh/uv/getting-started/installation/) instead:

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Restart the terminal and check `command -v uvx`. Choose one uv installation method.

## 2. Install and enable the Blender add-on

The maintained upstream is [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender), formerly `blender-mcp`. Upstream recommends `mcp-for-blender` for new installs. The supplied `glatinone/blender-mcp` URL is a fork, not the upstream repository. Use the same package for the add-on and MCP server:

```sh
DISABLE_TELEMETRY=true uvx mcp-for-blender install-addon
uvx mcp-for-blender addon-paths
blender
```

In Blender, open Edit → Preferences → Add-ons and enable **MCP for Blender** (older versions may say **Blender MCP**). In the 3D Viewport, press **N**, open its sidebar tab and check that the server is running. Click **Start MCP Server** if necessary. Leave Blender open.

If no configuration directory is detected, launch Blender once and save preferences, close it, then retry the install command. Manual fallback: download [upstream addon.py](https://github.com/ahujasid/mcp-for-blender/blob/main/addon.py), choose Install from Disk in Blender's Add-ons preferences, and enable it. Labels vary by Blender/add-on version.

Keep the add-on socket bound to loopback on port `9876`. The client host setting below does not control the add-on's listening interface. Disable unused external asset/generation integrations. The add-on permits Blender Python execution; save existing work before scene changes. Disable telemetry consent in add-on preferences as well; the client config sets `DISABLE_TELEMETRY=true`.

## 3. Open this project

```sh
code /home/ryo/meme-proj/otis
```

For a downloaded starter archive:

```sh
mkdir -p ~/Projects
unzip ~/Downloads/OTIS-MCP-Starter.zip -d ~/Projects/
code ~/Projects/OTIS-MCP-Starter
```

If `code` is unavailable, use File → Open Folder. Open the folder containing `.vscode/`, `references/`, `prompts/` and `output/`. See [references/README.md](references/README.md) for the actual local image mapping; the numbered upload filenames in the brief are not the filenames present on disk.

## 4. Register MCP with your chosen agent

### VS Code workspace MCP

[.vscode/mcp.json](.vscode/mcp.json) contains:

```json
{
  "servers": {
    "blender": {
      "type": "stdio",
      "command": "uvx",
      "args": ["mcp-for-blender"],
      "env": {
        "BLENDER_HOST": "localhost",
        "BLENDER_PORT": "9876",
        "DISABLE_TELEMETRY": "true"
      }
    }
  }
}
```

The top-level key is `servers` for this file. Other clients may use different formats. See [VS Code's configuration reference](https://code.visualstudio.com/docs/agents/reference/mcp-configuration).

Open the Command Palette with Ctrl+Shift+P, select **MCP: List Servers**, find `blender` and start it. Enable the tools in your agent. If you use an extension with its own MCP settings, configure that extension instead. See [VS Code's MCP setup documentation](https://code.visualstudio.com/docs/agent-customization/mcp-servers).

### Codex CLI or Codex IDE extension

Codex stores MCP settings in `config.toml`; the CLI and IDE extension share them. Register the server in a local terminal after installing uv:

```sh
codex mcp add blender \
  --env BLENDER_HOST=localhost \
  --env BLENDER_PORT=9876 \
  --env DISABLE_TELEMETRY=true \
  -- uvx mcp-for-blender
codex mcp list
```

Restart the Codex extension/session so it discovers the new tools. In the CLI, `/mcp` shows active servers. Registration is not a connection test. This registration command was checked against the installed CLI's help, but not executed because the session cannot write the protected settings. [Official Codex MCP documentation](https://learn.chatgpt.com/docs/extend/mcp?surface=cli).

### Other agents, including “Seastra”

Seastra's exact product and configuration format remain unverified. Register a **stdio** server with command `uvx`, argument `mcp-for-blender`, and the three environment values shown above using the agent's documented settings. Do not assume it reads `.vscode/mcp.json` or accepts an `mcpServers` object.

Use one active MCP client for Blender. Do not also launch the stdio server in a regular terminal; the selected client launches it. The `install-addon` and `addon-paths` commands above are maintenance commands.

## 5. Connection test and reconstruction

First run [prompts/01-CONNECTION-TEST.md](prompts/01-CONNECTION-TEST.md). Success requires an actual tool response confirming the mesh `OTIS_MCP_TEST`, plus its presence in Blender's Outliner. Stop if tools are unavailable or return an error.

Only after that succeeds, run [prompts/02-OTIS-RECONSTRUCTION.md](prompts/02-OTIS-RECONSTRUCTION.md). It contains the shape constraints, staged modeling workflow, render comparisons, review gates and correction prompt. Preserve all original references and existing work.

## 6. Troubleshooting

| Problem | Check |
| --- | --- |
| `uvx` missing or `spawn uvx ENOENT` | Run `command -v uvx`. Install uv if absent; otherwise put the returned absolute executable path in the active client's config and restart it. |
| Add-on absent | Run `uvx mcp-for-blender addon-paths`; retry installation after Blender has created its preferences, or install `addon.py` manually. |
| Sidebar missing | Enable the add-on; press N while the pointer is inside the 3D Viewport. |
| Agent has no Blender tools | Check the active agent's MCP registration and tool access. A VS Code server entry alone does not connect every extension. |
| Connection refused on 9876 | Start the Blender add-on server and check host/port. `localhost` must refer to the same machine/network namespace on both ends. |
| Python dependency installation fails | Try args `["--python", "3.11", "mcp-for-blender"]` and env `"UV_PYTHON_PREFERENCE": "only-managed"`, then restart the client. This may download a managed Python. |
| Multiple clients or erratic commands | Stop the extra MCP client and restart the selected client and Blender add-on. |
| Missing Copilot functionality in Code-OSS | Use your existing compatible agent or Microsoft's VS Code distribution; Copilot is optional. |
| Operations time out | Divide work into blockout, face, folds, materials, rendering and export. Inspect the scene before retrying a write that may already have succeeded. |
| Generic or inaccurate model | Use the correction prompt; fix silhouette and face before adding detail or final exports. |

Collect exact MCP client logs and Blender console errors if a connection fails. Do not label the setup connected until a Blender scene-inspection tool succeeds.

## 7. Outputs and scope

The final source is `output/OTIS.blend`; export `output/OTIS.glb` from only `OTIS_MODEL` mesh geometry/materials. Produce the five named renders under `output/renders/`. Reopen the `.blend` and inspect/reimport the GLB in a separate verification scene to prove they contain editable geometry and materials.

Keep incremental milestones. Do not overwrite existing work without permission; save a new milestone while awaiting any required overwrite decision. Reference planes, staging objects, lights and cameras must not enter the GLB.

The images use perspective and do not uniquely determine hidden geometry. In particular, the top reference is elevated toward the face, and the side reference is slightly oblique. Match those cameras for comparisons instead of treating the photos as exact orthographic drawings. Document remaining deviations honestly.

Keep `.blend` as the master for a future website. Decimation, compression, rigs and facial animation come after likeness approval. Blender modeling/export documentation is available in the [Blender manual](https://docs.blender.org/manual/en/latest/).
