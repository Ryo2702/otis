# CONNECTION TEST — USE TOOLS, NOT EXPLANATIONS

1. Call the Blender MCP scene-inspection tool and report the current scene and objects. If tools are missing or a call fails, stop and report the actual error or missing capability. Do not claim a connection.
2. Create a separate, empty scene named `OTIS_MCP_CONNECTION_TEST` without deleting or replacing existing scenes. If that scene or `OTIS_MCP_TEST` already exists, inspect it first; do not overwrite or rename existing work to make this test pass.
3. In the new test scene, create a small mesh cube named exactly `OTIS_MCP_TEST` at world origin and assign a simple material. Leave existing OTIS work untouched.
4. Call scene/object inspection again. Confirm the exact object name, mesh type, world location and assigned material using actual tool results. Report the test scene's name so the user can locate it in Blender.
5. Success requires tool-confirmed geometry and a visible object in Blender's Outliner. A chat claim alone is not evidence.
6. Delete only the cube created by this test, and only after confirming it. Inspect the test scene again to verify removal. Restore the previously active scene; leave pre-existing objects unchanged.

Keep operations short. If a write times out, inspect before retrying to avoid duplicates. Do not save over an existing `.blend` file during this test.
