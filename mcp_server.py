import re
import ipaddress

from urllib.parse import urlsplit
from email.utils import parseaddr
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Spam Research Tools")


# Tool 1: Sender analysis
@mcp.tool()
def analyze_sender(
    sender: str,
    reply_to: str = ""
) -> dict:
    """Analyze sender and Reply-To identities."""

    display_name, email_address = parseaddr(sender)

    sender_domain = (
        email_address.rsplit("@", 1)[-1].lower()
        if "@" in email_address
        else None
    )

    reply_address = parseaddr(reply_to)[1]

    reply_domain = (
        reply_address.rsplit("@", 1)[-1].lower()
        if "@" in reply_address
        else None
    )

    free_email_domains = {
        "gmail.com",
        "hotmail.com",
        "outlook.com",
        "yahoo.com",
        "aol.com"
    }

    return {
        "display_name": display_name,
        "sender_email": email_address,
        "sender_domain": sender_domain,
        "reply_to_domain": reply_domain,
        "reply_to_mismatch": (
            sender_domain != reply_domain
            if sender_domain and reply_domain
            else None
        ),
        "free_email_provider": (
            sender_domain in free_email_domains
            if sender_domain else None
        )
    }


# Tool 2: Extract URLs
@mcp.tool()
def extract_urls(body: str) -> dict:
    """Extract HTTP and HTTPS URLs without opening them."""

    urls = re.findall(
        r'https?://[^\s<>"\']+',
        body,
        flags=re.IGNORECASE
    )

    urls = list(dict.fromkeys(urls))

    return {
        "url_count": len(urls),
        "urls": urls[:20],
        "truncated": len(urls) > 20
    }


# Tool 3: URL analysis
@mcp.tool()
def analyze_url(url: str) -> dict:
    """Analyze URL properties without visiting it."""

    try:
        parsed = urlsplit(url)
        domain = parsed.hostname or ""

        try:
            ipaddress.ip_address(domain)
            is_ip = True
        except ValueError:
            is_ip = False

        return {
            "url": url,
            "domain": domain,
            "scheme": parsed.scheme,
            "uses_https": parsed.scheme == "https",
            "ip_address_as_host": is_ip,
            "contains_userinfo": (
                parsed.username is not None
            ),
            "contains_punycode": "xn--" in domain,
            "url_length": len(url),
            "domain_length": len(domain),
            "reputation": "not_checked"
        }

    except ValueError:
        return {"error": "Invalid URL structure"}


if __name__ == "__main__":
    mcp.run(transport="stdio")