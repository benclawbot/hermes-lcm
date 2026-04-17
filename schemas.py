"""Tool schemas for LCM — what the LLM sees."""

LCM_GREP = {
    "name": "lcm_grep",
    "description": (
        "Search the full conversation history — raw messages AND summaries "
        "across all depths. Use this to find specific topics, decisions, "
        "file paths, or error messages from earlier in the conversation, "
        "even if those turns have been compacted. Returns matches with "
        "depth labels showing where in the hierarchy each result lives."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": (
                    "Search query (FTS5 syntax: keywords, phrases, OR/NOT). "
                    "FTS5 defaults to AND matching, so prefer 1-3 distinctive terms or one quoted multi-word phrase. "
                    "Wrap exact phrases in quotes. Short CJK fragments and emoji-heavy queries may use substring fallback instead of plain FTS token matching."
                ),
            },
            "limit": {
                "type": "integer",
                "description": "Max results to return (default 10)",
                "default": 10,
            },
            "sort": {
                "type": "string",
                "enum": ["recency", "relevance", "hybrid"],
                "description": (
                    "How to order matches. 'recency' favors newer hits, 'relevance' favors strongest FTS matches, "
                    "and 'hybrid' keeps strong older matches competitive while still boosting newer context."
                ),
                "default": "recency",
            },
            "sessions": {
                "type": "array",
                "items": {"type": "string"},
                "description": (
                    "Optional list of additional session IDs to search beyond the current session. "
                    "Omit or pass empty array to search only the active session. "
                    "Useful for searching across all Telegram DMs or all sessions for a platform."
                ),
            },
        },
        "required": ["query"],
    },
}

LCM_DESCRIBE = {
    "name": "lcm_describe",
    "description": (
        "Inspect a summary node's subtree metadata WITHOUT loading full "
        "content. Returns token counts, child manifest, and expand hints. "
        "Use this to plan retrieval strategy before spending tokens on "
        "lcm_expand. If called with no node_id, returns the top-level "
        "DAG overview for the current session."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "node_id": {
                "type": "integer",
                "description": "Summary node ID to inspect. Omit for session overview.",
            },
        },
        "required": [],
    },
}

LCM_EXPAND = {
    "name": "lcm_expand",
    "description": (
        "Recover the original detail behind a summary node. Given a node_id, "
        "returns the source messages or lower-depth summaries that were "
        "compacted into that node. Use after lcm_describe to drill into "
        "specific parts of the conversation history."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "node_id": {
                "type": "integer",
                "description": "Summary node ID to expand",
            },
            "max_tokens": {
                "type": "integer",
                "description": "Token budget for returned content (default 4000)",
                "default": 4000,
            },
        },
        "required": ["node_id"],
    },
}

LCM_STATUS = {
    "name": "lcm_status",
    "description": (
        "Get a quick health overview of the LCM engine for the current session. "
        "Shows compression count, store size, DAG depth distribution, context usage, "
        "and active configuration. Use this to understand how much history has been "
        "compacted and how the engine is performing."
    ),
    "parameters": {
        "type": "object",
        "properties": {},
        "required": [],
    },
}

LCM_DOCTOR = {
    "name": "lcm_doctor",
    "description": (
        "Run diagnostics on the LCM database and configuration. Checks database "
        "integrity, detects orphaned DAG nodes, validates configuration, and "
        "reports potential issues. Use this to troubleshoot problems or verify "
        "a healthy setup."
    ),
    "parameters": {
        "type": "object",
        "properties": {},
        "required": [],
    },
}

LCM_EXPAND_QUERY = {
    "name": "lcm_expand_query",
    "description": (
        "Answer a natural-language question using expanded LCM context. Provide a prompt, and either "
        "query matching summaries to expand or explicit node_ids to inspect. Uses the expansion path "
        "instead of the summarization path so retrieval/synthesis can use a different model or timeout."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "prompt": {
                "type": "string",
                "description": "The question or task to answer from expanded LCM context",
            },
            "query": {
                "type": "string",
                "description": "Optional search query used to find candidate summaries before expansion",
            },
            "node_ids": {
                "type": "array",
                "items": {"type": "integer"},
                "description": "Optional explicit summary node IDs to expand instead of searching",
            },
            "max_results": {
                "type": "integer",
                "description": "Max candidate summaries to expand when using query (default 5)",
                "default": 5,
            },
            "max_tokens": {
                "type": "integer",
                "description": "Max answer tokens for synthesis (default 2000)",
                "default": 2000,
            },
        },
        "required": ["prompt"],
    },
}

LCM_DB_SIZE = {
    "name": "lcm_db_size",
    "description": (
        "Report the on-disk size of the LCM SQLite database and a per-session breakdown "
        "of message and DAG node counts. Use this to monitor storage growth and decide "
        "when to run lcm_prune_sessions."
    ),
    "parameters": {
        "type": "object",
        "properties": {},
        "required": [],
    },
}

LCM_EXPORT_SESSION = {
    "name": "lcm_export_session",
    "description": (
        "Export all data for a specific session (messages and DAG nodes) as a JSON blob. "
        "Use this to back up a session before deleting it with lcm_prune_sessions."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "session_id": {
                "type": "string",
                "description": "The session ID to export. Defaults to the current session if omitted.",
            },
        },
        "required": [],
    },
}

LCM_PRUNE_SESSIONS = {
    "name": "lcm_prune_sessions",
    "description": (
        "Delete all data (messages and DAG nodes) for sessions older than a specified number of days. "
        "Sessions matching ignore_session_patterns or stateless_session_patterns are skipped. "
        "IMPORTANT: Export with lcm_export_session first. This operation is irreversible."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "older_than_days": {
                "type": "integer",
                "description": "Delete sessions with no messages in the last N days (default 30). Set to 0 to delete everything.",
                "default": 30,
            },
            "dry_run": {
                "type": "boolean",
                "description": "If true, return what would be deleted without deleting anything (default true).",
                "default": True,
            },
        },
        "required": [],
    },
}
