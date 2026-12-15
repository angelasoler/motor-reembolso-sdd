#!/usr/bin/env python3
"""Converte transcripts JSONL (Antigravity / Claude Code) em dump Markdown fiel."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

TRANSCRIPT_NOT_FOUND = 2


def find_transcript(
    explicit_input: Path | None,
    artifact_dir: Path | None,
    conversation_id: str | None,
) -> Path | None:
    if explicit_input is not None:
        return explicit_input if explicit_input.is_file() else None

    candidates: list[Path] = []
    if artifact_dir is not None:
        logs_dir = artifact_dir / ".system_generated" / "logs"
        candidates.extend(
            [
                logs_dir / "transcript_full.jsonl",
                logs_dir / "transcript.jsonl",
            ]
        )

    if conversation_id:
        conv_short = conversation_id.split("/")[-1]
        gemini_root = Path.home() / ".gemini"
        for product in ("jetski", "antigravity", "antigravity-cli", "antigravity-ide"):
            brain = gemini_root / product / "brain"
            if not brain.is_dir():
                continue
            for match in brain.rglob(conv_short):
                if match.is_dir():
                    logs_dir = match / ".system_generated" / "logs"
                    candidates.extend(
                        [
                            logs_dir / "transcript_full.jsonl",
                            logs_dir / "transcript.jsonl",
                        ]
                    )

    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def next_session_number(sessions_dir: Path) -> int:
    if not sessions_dir.is_dir():
        return 1
    numbers: list[int] = []
    for path in sessions_dir.iterdir():
        m = re.match(r"^(\d+)-", path.name)
        if m:
            numbers.append(int(m.group(1)))
    return max(numbers, default=0) + 1


def _extract_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                item_type = item.get("type")
                if item_type == "text" and isinstance(item.get("text"), str):
                    parts.append(item["text"])
                elif isinstance(item.get("content"), str):
                    parts.append(item["content"])
        return "\n".join(p for p in parts if p)
    if isinstance(content, dict):
        if isinstance(content.get("text"), str):
            return content["text"]
        if isinstance(content.get("content"), str):
            return content["content"]
    return ""


def _format_tool_block(
    name: str,
    tool_input: Any = None,
    tool_output: Any = None,
    summary: str = "",
) -> str:
    title = f"🔧 `{name}`"
    if summary:
        title += f" — {summary}"

    lines = ["<details>", f"<summary>{title}</summary>", ""]
    if tool_input is not None:
        lines.append("**Entrada:**")
        if isinstance(tool_input, (dict, list)):
            lines.append("```json")
            lines.append(json.dumps(tool_input, ensure_ascii=False, indent=2))
            lines.append("```")
        else:
            lines.append("```text")
            lines.append(str(tool_input))
            lines.append("```")
        lines.append("")

    if tool_output is not None:
        lines.append("**Saída:**")
        lines.append("```text")
        if isinstance(tool_output, (dict, list)):
            lines.append(json.dumps(tool_output, ensure_ascii=False, indent=2))
        else:
            lines.append(str(tool_output).rstrip())
        lines.append("```")
        lines.append("")

    lines.append("</details>")
    return "\n".join(lines)


def _normalize_event(raw: dict[str, Any]) -> list[str]:
    """Extrai blocos Markdown de um evento JSONL (Antigravity ou Claude Code)."""
    blocks: list[str] = []

    # Formato Claude Code / OpenAI-like com message.{role, content}
    msg = raw.get("message") if isinstance(raw.get("message"), dict) else raw
    role = (
        msg.get("role") or raw.get("role") or raw.get("author") or raw.get("type") or ""
    ).lower()

    # Chamada de ferramenta explícita (Antigravity step / tool_call)
    if "tool_call" in raw or "toolCall" in raw or role in {"tool_use", "tool_call"}:
        tc = raw.get("tool_call") or raw.get("toolCall") or raw
        name = tc.get("name") or tc.get("toolName") or "tool"
        args = tc.get("args") or tc.get("arguments") or tc.get("input")
        out = tc.get("output") or tc.get("result") or raw.get("output")
        summary = tc.get("summary") or ""
        blocks.append(_format_tool_block(name, args, out, summary))
        return blocks

    if role in {"tool_result", "tool"}:
        name = raw.get("tool_name") or raw.get("name") or "tool"
        out = raw.get("output") or raw.get("result") or msg.get("content")
        blocks.append(_format_tool_block(name, None, out))
        return blocks

    content = msg.get("content") if "content" in msg else raw.get("text")

    if role in {"user", "human"}:
        text = _extract_text(content).strip()
        if text:
            blocks.append(f"## Usuário\n\n{text}")
        if isinstance(content, list):
            for item in content:
                if isinstance(item, dict) and item.get("type") == "tool_result":
                    blocks.append(
                        _format_tool_block(
                            item.get("name") or "tool_result",
                            None,
                            item.get("content"),
                        )
                    )
        return blocks

    if role in {"assistant", "model"}:
        if isinstance(content, str):
            text = content.strip()
            if text:
                blocks.append(f"## Assistente\n\n{text}")
        elif isinstance(content, list):
            text_parts: list[str] = []
            tool_blocks: list[str] = []
            for item in content:
                if not isinstance(item, dict):
                    continue
                itype = item.get("type")
                if itype == "text" and item.get("text"):
                    text_parts.append(item["text"].strip())
                elif itype in {"tool_use", "function_call"}:
                    tool_blocks.append(
                        _format_tool_block(
                            item.get("name") or "tool",
                            item.get("input") or item.get("args"),
                            item.get("output"),
                        )
                    )
            if text_parts:
                blocks.append("## Assistente\n\n" + "\n\n".join(text_parts))
            blocks.extend(tool_blocks)
        else:
            text = _extract_text(content).strip()
            if text:
                blocks.append(f"## Assistente\n\n{text}")
        return blocks

    return blocks


def render_markdown(
    transcript_path: Path,
    session_num: int,
    slug: str,
) -> str:
    title = slug.replace("-", " ").strip().capitalize() or "Sessão"
    header = [
        f"# Sessão {session_num:02d} — {title}",
        "",
        f"- **Data:** {date.today().isoformat()}",
        "- **Harness:** Antigravity (AGY)",
        f"- **Origem:** dump direto (`{transcript_path.name}`)",
        "",
        "---",
        "",
    ]

    body: list[str] = []
    with transcript_path.open("r", encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                event = json.loads(stripped)
            except json.JSONDecodeError as exc:
                body.append(f"> ⚠️ Linha {line_no} ignorada (JSON inválido: {exc})")
                continue
            if isinstance(event, dict):
                body.extend(_normalize_event(event))

    if not body:
        body.append("> *(Transcript vazio — nenhuma mensagem encontrada.)*")

    return "\n\n".join(["\n".join(header).rstrip(), *body]) + "\n"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Exporta transcript JSONL completo para Markdown."
    )
    parser.add_argument("--input", type=Path, default=None, help="Caminho do JSONL.")
    parser.add_argument(
        "--artifact-dir",
        type=Path,
        default=None,
        help="Diretório de artefatos da conversa.",
    )
    parser.add_argument(
        "--conversation-id",
        type=str,
        default=None,
        help="ID da conversa para localizar transcript.",
    )
    parser.add_argument(
        "--sessions-dir",
        type=Path,
        default=Path("docs/sessions"),
        help="Diretório de saída das sessões.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Caminho explícito do arquivo Markdown de saída.",
    )
    parser.add_argument(
        "--slug",
        type=str,
        default="sessao",
        help="Descrição curta para compor o nome NN-slug.md.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    transcript = find_transcript(args.input, args.artifact_dir, args.conversation_id)
    if transcript is None:
        print(
            "TRANSCRIPT_NOT_FOUND: nenhum transcript_full.jsonl ou transcript.jsonl "
            "materializado em disco. Use o Modo 2 (fallback verbatim).",
            file=sys.stderr,
        )
        return TRANSCRIPT_NOT_FOUND

    session_num = next_session_number(args.sessions_dir)
    if args.output is not None:
        output_path = args.output
    else:
        clean_slug = re.sub(r"[^a-z0-9-]+", "-", args.slug.lower()).strip("-")
        clean_slug = clean_slug or "sessao"
        output_path = args.sessions_dir / f"{session_num:02d}-{clean_slug}.md"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    markdown = render_markdown(transcript, session_num, args.slug)
    output_path.write_text(markdown, encoding="utf-8")
    print(str(output_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
