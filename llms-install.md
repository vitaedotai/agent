# Install Vitae for an assistant

1. Identify the client and use the corresponding [README installation path](README.md).
2. For skill-only setup, install the operating skill with `bunx skills add vitaedotai/agent --skill vitae`. The recruiter workflows are a separate set: `bunx skills add vitaedotai/skills`. Neither configures tools.
3. For tool access, register `https://mcp.vitae.ai/mcp` as a remote Streamable HTTP MCP server named `vitae`.
4. Use the client's OAuth flow. Leave browser consent and account selection to the user. Never request credentials in chat.
5. Confirm the intended workspace. Verify the connection with `get_workspace` with action `agent_status` and `input: {}`; for a visible test use `get_work` with action `list_tasks`. Stop on auth or permission failures; do not change accounts automatically. An area-off answer is not an authentication failure: report it without starting sign-in again.
6. Report what was installed, whether authentication succeeded, and any remaining user step. No writes are needed for setup.
