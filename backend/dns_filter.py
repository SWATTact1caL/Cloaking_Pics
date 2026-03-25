"""
DNS-level Request Filtering Layer

Blocks network requests to known tracking and ad-serving domains
by intercepting DNS queries and returning null responses.

Usage:
  - Standalone: Use with Pi-hole / NextDNS API
  - Local: Modify system resolver or app-level socket interception
  - Reference: https://github.com/pi-hole/pi-hole
"""

import logging
import socket
from typing import Set, Dict, List, Optional   # ← Added Optional

logger = logging.getLogger(__name__)


class DNSBlocklist:
    """Maintains and checks domain blocklist."""
    
    TRACKER_DOMAINS = {
        # Google
        "ads.google.com", "doubleclick.net", "googleadservices.com",
        "googlesyndication.com", "google-analytics.com", "analytics.google.com",
        
        # Facebook/Meta
        "facebook.com", "fbcdn.net", "connect.facebook.net",
        
        # Twitter/X
        "twitter.com", "t.co", "analytics.twitter.com",
        
        # Amazon
        "amazon-adsystem.com", "aax.amazon-adsystem.com",
        
        # Criteo, Taboola, Outbrain
        "criteo.com", "taboola.com", "outbrain.com",
        
        # General tracking
        "segment.com", "bugsnag.com", "sentry.io",
        "amplitude.com", "intercom.io", "mixpanel.com",
    }
    
    def __init__(self, custom_blocklist: Optional[Set[str]] = None):  # ← FIX: Line 46
        """
        Initialize blocker with default + custom domains.
        
        Args:
            custom_blocklist: Additional domains to block
        """
        self.blocklist = self.TRACKER_DOMAINS.copy()
        if custom_blocklist:
            self.blocklist.update(custom_blocklist)
        logger.info(f"DNS blocklist initialized with {len(self.blocklist)} domains")
    
    def is_blocked(self, domain: str) -> bool:
        """Check if domain is in blocklist (exact + subdomain match)."""
        domain = domain.lower().strip()
        
        # Exact match
        if domain in self.blocklist:
            return True
        
        # Subdomain match (e.g., img.ads.google.com blocks ads.google.com)
        parts = domain.split(".")
        for i in range(len(parts)):
            parent = ".".join(parts[i:])
            if parent in self.blocklist:
                return True
        
        return False
    
    def add_domain(self, domain: str):
        """Add domain to blocklist."""
        self.blocklist.add(domain.lower())
    
    def remove_domain(self, domain: str):
        """Remove domain from blocklist."""
        self.blocklist.discard(domain.lower())


class DNSFilter:
    """
    DNS request filter — intercepts and blocks tracker requests.
    
    Works at socket level to prevent DNS resolution of blocked domains.
    """
    
    def __init__(self, blocklist: Optional[DNSBlocklist] = None):  # ← FIX: Line 91
        """
        Initialize DNS filter.
        
        Args:
            blocklist: DNSBlocklist instance (creates default if None)
        """
        self.blocklist = blocklist or DNSBlocklist()
        self._original_getaddrinfo = socket.getaddrinfo
        self._patch_socket()
    
    def _patch_socket(self):
        """Monkey-patch socket.getaddrinfo to filter DNS queries."""
        def filtered_getaddrinfo(host, port, family=0, socktype=0, proto=0, flags=0):
            if self.blocklist.is_blocked(host):
                logger.warning(f"🚫 DNS blocked: {host}")
                raise socket.gaierror(socket.EAI_NONAME, "Name or service not known")
            
            return self._original_getaddrinfo(host, port, family, socktype, proto, flags)
        
        socket.getaddrinfo = filtered_getaddrinfo
        logger.info("Socket DNS filtering enabled")
    
    def restore_socket(self):
        """Restore original socket behavior."""
        socket.getaddrinfo = self._original_getaddrinfo
        logger.info("Socket filtering disabled")


class NextDNSAdapter:
    """
    Optional: Query NextDNS API for blocklist updates.
    
    Requires: NextDNS account + API token
    """
    
    def __init__(self, api_token: Optional[str] = None):  # ← FIX: Line 127
        """
        Initialize NextDNS adapter.
        
        Args:
            api_token: NextDNS API token (from dashboard)
        """
        self.api_token = api_token
        self.api_url = "https://api.nextdns.io"
    
    def fetch_blocklist(self, profile_id: str) -> Set[str]:
        """
        Fetch blocked domain list from NextDNS profile.
        
        Args:
            profile_id: NextDNS profile ID
        
        Returns:
            Set of blocked domains
        """
        if not self.api_token:
            logger.warning("NextDNS API token not set")
            return set()
        
        try:
            import requests
            
            headers = {"Authorization": f"Bearer {self.api_token}"}
            url = f"{self.api_url}/profiles/{profile_id}/dnsconfig"
            
            resp = requests.get(url, headers=headers, timeout=5)
            resp.raise_for_status()
            
            # Parse NextDNS response (format varies)
            # This is a placeholder — adapt to actual API response
            data = resp.json()
            blocklist = set()
            
            if "blocked_domains" in data:
                blocklist = set(data["blocked_domains"])
            
            logger.info(f"Fetched {len(blocklist)} domains from NextDNS")
            return blocklist
        
        except Exception as e:
            logger.error(f"NextDNS fetch failed: {e}")
            return set()


# ═══════════════════════════════════════════════════════════
# INTEGRATION WITH MAIN CLOAKING PIPELINE
# ═══════════════════════════════════════════════════════════

def enable_dns_filtering(custom_blocklist: Optional[Set[str]] = None) -> DNSFilter:  # ← FIX: Line 180
    """
    Enable DNS filtering globally for this process.
    
    Args:
        custom_blocklist: Additional domains to block
    
    Returns:
        DNSFilter instance
    
    Example:
        dns_filter = enable_dns_filtering()
        # Now all DNS queries to blocked domains will fail
        
        # Later, restore:
        dns_filter.restore_socket()
    """
    blocklist = DNSBlocklist(custom_blocklist)
    dns_filter = DNSFilter(blocklist)
    return dns_filter