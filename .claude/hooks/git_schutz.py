"""PreToolUse-Hook: Git nur unter der Identität des angemeldeten Nutzers.

Blockiert Shell-Befehle, die einen Commit Claude zuschreiben, die
Git-Identität überschreiben, die Git-Hooks umgehen oder force-pushen.
"""
import json
import re
import subprocess
import sys


# Spuren, die einen Commit Claude oder Anthropic zuschreiben würden.
CLAUDE_SPUREN = (r"co-authored-by:[^\n]*(claude|anthropic)"
                 r"|noreply@anthropic\.com"
                 r"|generated with \[?claude"
                 r"|claude-session:")

# Jede Regel: Muster im Befehl und Begründung, die Claude angezeigt wird.
REGELN = [
    (r"\bcommit\b[^\n|;&]*\s--author\b",
     "Kein --author: Commits laufen nur unter der Git-Identität des Nutzers."),
    (r"\s-c\s+[\"']?(user|author|committer)\.",
     "Kein 'git -c user.*': Die Git-Identität wird nicht überschrieben."),
    (r"GIT_(AUTHOR|COMMITTER)_(NAME|EMAIL)",
     "GIT_AUTHOR_* und GIT_COMMITTER_* werden nicht gesetzt."),
    (r"\bconfig\b[^\n|;&]*\b(user|author|committer)\.(name|email)\b"
     r"[ \t]+(?!\d*>)[\"']?[^\s|;&>\"']",
     "user.name und user.email werden nicht geändert."),
    (r"\bconfig\b[^\n|;&]*--(unset|unset-all|remove-section)\b"
     r"[^\n|;&]*\b(user|author|committer)\b",
     "Die Git-Identität wird nicht gelöscht."),
    (r"--no-verify\b",
     "Git-Hooks werden nie übersprungen."),
    (r"core\.hookspath\s*=|--unset[^\n|;&]*core\.hookspath"
     r"|core\.hookspath[ \t]+(?!\.githooks\b)(?!\d*>)[^\s|;&>]",
     "core.hooksPath bleibt auf .githooks."),
    (r"\bgit\s+(-C\s+(\"[^\"]*\"|\S+)\s+)?push\b[^\n|;&]*"
     r"(\s--force|\s-[a-z]*f[a-z]*\b|\s\+\S)",
     "Kein Force-Push auf das gemeinsame Repo."),
]


def ablehnen(grund):
    """Gib Claude Code die Ablehnung als JSON zurück."""
    antwort = {"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": grund + " Siehe CLAUDE.md, Abschnitt 'Git'.",
    }}
    print(json.dumps(antwort))
    sys.exit(0)


def hooks_aktiv(ordner):
    """Prüfe, ob die Git-Hooks des Repos eingeschaltet sind."""
    try:
        ergebnis = subprocess.run(["git", "config", "core.hooksPath"], cwd=ordner,
                                  capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        # Ohne Git lässt sich nichts prüfen; der Git-Befehl scheitert dann ohnehin.
        return True
    return ergebnis.stdout.strip() == ".githooks"


def main():
    daten = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    befehl = daten.get("tool_input", {}).get("command", "")

    # Nur Befehle prüfen, die Git aufrufen oder Git-Variablen setzen.
    if not re.search(r"\bgit\b|GIT_", befehl, re.IGNORECASE):
        return

    for muster, grund in REGELN:
        if re.search(muster, befehl, re.IGNORECASE):
            ablehnen(grund)

    # Zuschreibungen zählen nur in Befehlen, die Commits oder Tags anlegen.
    legt_commit_an = re.search(r"\bgit\b.*\b(commit|tag|notes)\b", befehl,
                               re.IGNORECASE | re.DOTALL)
    if legt_commit_an and re.search(CLAUDE_SPUREN, befehl, re.IGNORECASE):
        ablehnen("Keine Zuschreibung an Claude oder Anthropic "
                 "(Co-Authored-By, Generated with Claude Code).")

    # Commit und Push nur, wenn die Git-Hooks des Repos aktiv sind.
    if re.search(r"\bgit\s+(-C\s+\S+\s+)?(commit|push)\b", befehl, re.IGNORECASE):
        if not hooks_aktiv(daten.get("cwd") or "."):
            ablehnen("Die Git-Hooks sind aus. Zuerst "
                     "'git config core.hooksPath .githooks' ausführen.")


if __name__ == "__main__":
    main()
