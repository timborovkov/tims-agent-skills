# AI stack preferences

- LangChain and LangGraph for agent/workflow orchestration when useful.
- LangChain middleware for cross-cutting agent concerns: tool selection, human-in-the-loop approval/checkpoints, conversation summarization, guardrails, retries, tracing hooks, context management.
- LangSmith for tracing/evaluation when AI behavior needs observability.
- Vercel AI SDK, including its UI utilities, for streaming/chat UI when appropriate.
- OpenRouter as the default inference gateway unless the project explicitly requires direct provider SDKs.
- Model definitions and routing live in versioned config files in code, not env vars. Env vars hold only secrets and deployment-specific endpoints.
