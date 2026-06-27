"""
SentinelAI — Log Format Parsers

Pre-processing parsers that extract relevant sections from different log formats
to reduce token usage when sending to the AI model.
"""

import re
from typing import List, Dict, Tuple


class LogParser:
    """Base log parser with common utilities."""

    @staticmethod
    def truncate_content(content: str, max_lines: int = 500) -> Tuple[str, int]:
        """Truncate log content to a maximum number of lines.

        Returns:
            Tuple of (truncated_content, total_line_count).
        """
        lines = content.strip().split("\n")
        total = len(lines)
        if total <= max_lines:
            return content, total
        # Keep first and last portions for context
        head = lines[: max_lines // 2]
        tail = lines[-(max_lines // 2) :]
        truncated = (
            "\n".join(head)
            + f"\n\n... [{total - max_lines} lines omitted] ...\n\n"
            + "\n".join(tail)
        )
        return truncated, total

    @staticmethod
    def detect_log_type(content: str, filename: str) -> str:
        """Detect log type from filename and content patterns."""
        fname_lower = filename.lower()

        if "auth" in fname_lower:
            return "auth.log"
        elif "syslog" in fname_lower or "system" in fname_lower:
            return "syslog"
        elif "apache" in fname_lower or "access" in fname_lower or "nginx" in fname_lower:
            return "apache.log"
        elif "firewall" in fname_lower or "iptables" in fname_lower or "ufw" in fname_lower:
            return "firewall.log"
        elif fname_lower.endswith(".json"):
            return "json"
        elif fname_lower.endswith(".csv"):
            return "csv"
        else:
            # Try content-based detection
            if "sshd" in content[:2000] or "pam_unix" in content[:2000]:
                return "auth.log"
            elif "kernel" in content[:2000] or "systemd" in content[:2000]:
                return "syslog"
            elif "HTTP/" in content[:2000] and ('"GET' in content[:2000] or '"POST' in content[:2000]):
                return "apache.log"
            elif "BLOCK" in content[:2000] or "DROP" in content[:2000] or "DENY" in content[:2000]:
                return "firewall.log"
            return "generic"


class AuthLogParser(LogParser):
    """Parser for auth.log / secure log files."""

    # Patterns that indicate suspicious activity
    SUSPICIOUS_PATTERNS = [
        r"Failed password",
        r"authentication failure",
        r"Invalid user",
        r"Connection closed.*preauth",
        r"Accepted password.*from.*port",
        r"session opened for user root",
        r"sudo:.*COMMAND",
        r"BREAK-IN ATTEMPT",
        r"maximum authentication attempts",
        r"Disconnecting.*Too many authentication failures",
        r"pam_unix.*authentication failure",
        r"Bad protocol version",
    ]

    @classmethod
    def extract_suspicious(cls, content: str) -> str:
        """Extract lines matching suspicious patterns."""
        lines = content.split("\n")
        suspicious = []
        for line in lines:
            for pattern in cls.SUSPICIOUS_PATTERNS:
                if re.search(pattern, line, re.IGNORECASE):
                    suspicious.append(line)
                    break
        if suspicious:
            return "\n".join(suspicious)
        return content  # Return full content if no patterns match


class ApacheLogParser(LogParser):
    """Parser for Apache/Nginx access logs."""

    SUSPICIOUS_PATTERNS = [
        r"(?:SELECT|UNION|INSERT|DELETE|DROP|UPDATE).*(?:FROM|INTO|TABLE)",  # SQL injection
        r"<script",  # XSS
        r"\.\.\/",  # Directory traversal
        r"(?:etc/passwd|etc/shadow|proc/self)",  # File inclusion
        r"(?:eval|exec|system|passthru)\(",  # Code execution
        r'" [45]\d{2} ',  # 4xx/5xx errors
        r"(?:sqlmap|nikto|nmap|masscan|dirbuster|gobuster)",  # Scanner user agents
        r"wp-admin|wp-login|phpmyadmin|administrator",  # Common attack targets
        r"/shell|/cmd|/command",  # Web shells
    ]

    @classmethod
    def extract_suspicious(cls, content: str) -> str:
        """Extract lines with suspicious web requests."""
        lines = content.split("\n")
        suspicious = []
        for line in lines:
            for pattern in cls.SUSPICIOUS_PATTERNS:
                if re.search(pattern, line, re.IGNORECASE):
                    suspicious.append(line)
                    break
        if suspicious:
            return "\n".join(suspicious)
        return content


class FirewallLogParser(LogParser):
    """Parser for firewall logs (iptables, UFW, etc.)."""

    SUSPICIOUS_PATTERNS = [
        r"(?:DROP|BLOCK|DENY|REJECT)",
        r"SYN",  # SYN scanning
        r"port scan",
        r"flood",
        r"spoofed",
        r"INVALID",
    ]

    @classmethod
    def extract_suspicious(cls, content: str) -> str:
        """Extract lines with blocked/suspicious traffic."""
        lines = content.split("\n")
        suspicious = []
        for line in lines:
            for pattern in cls.SUSPICIOUS_PATTERNS:
                if re.search(pattern, line, re.IGNORECASE):
                    suspicious.append(line)
                    break
        if suspicious:
            return "\n".join(suspicious)
        return content


class SyslogParser(LogParser):
    """Parser for syslog files."""

    SUSPICIOUS_PATTERNS = [
        r"(?:error|critical|alert|emergency)",
        r"segfault",
        r"kernel.*Out of memory",
        r"(?:started|stopped).*(?:sshd|httpd|nginx|mysql|postgresql)",
        r"(?:failed|failure)",
        r"unauthorized",
        r"permission denied",
        r"(?:malware|virus|trojan|rootkit)",
    ]

    @classmethod
    def extract_suspicious(cls, content: str) -> str:
        """Extract lines with security-relevant system events."""
        lines = content.split("\n")
        suspicious = []
        for line in lines:
            for pattern in cls.SUSPICIOUS_PATTERNS:
                if re.search(pattern, line, re.IGNORECASE):
                    suspicious.append(line)
                    break
        if suspicious:
            return "\n".join(suspicious)
        return content


def preprocess_log(content: str, log_type: str) -> Tuple[str, int]:
    """Preprocess log content based on type.

    Returns:
        Tuple of (processed_content, total_line_count).
    """
    parsers = {
        "auth.log": AuthLogParser,
        "syslog": SyslogParser,
        "apache.log": ApacheLogParser,
        "firewall.log": FirewallLogParser,
    }

    parser_cls = parsers.get(log_type, LogParser)
    total_lines = len(content.strip().split("\n"))

    if hasattr(parser_cls, "extract_suspicious"):
        processed = parser_cls.extract_suspicious(content)
    else:
        processed = content

    # Truncate if still too large
    processed, _ = LogParser.truncate_content(processed, max_lines=500)
    return processed, total_lines
