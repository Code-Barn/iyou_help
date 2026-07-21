import re
import uuid


def did_to_hex_pubkey(did_str: str) -> str:
    """Convert DID to alphanumeric hex string for XMPP nodeprep compliance.
    
    Strips prefixes (did:key:), colons, and non-alphanumeric characters.
    Returns a plain hex string suitable for XMPP JID node identifiers.
    
    Args:
        did_str: A DID string like 'did:key:z6Mk...' or raw DID
        
    Returns:
        Cleaned alphanumeric hex string
    """
    # Remove common DID prefixes
    cleaned = re.sub(r'^did:key:', '', did_str, flags=re.IGNORECASE)
    cleaned = re.sub(r'^did:', '', cleaned, flags=re.IGNORECASE)
    
    # Remove all non-alphanumeric characters (keep only a-f, A-F, 0-9)
    cleaned = re.sub(r'[^a-fA-F0-9]', '', cleaned)
    
    # Ensure we have at least 8 characters for XMPP nodeprep
    if len(cleaned) < 8:
        # Pad with zeros if too short
        cleaned = cleaned.ljust(8, '0')
    
    return cleaned[:32]  # Limit to 32 chars for XMPP compatibility


def generate_coordination_room_jid() -> str:
    """Generate ephemeral XMPP MUC room JID for coordination.
    
    Format: help_<uuid4_hex[:12]>@conference.iyou.me
    
    Returns:
        Formatted JID string
    """
    uuid_hex = uuid.uuid4().hex
    room_id = uuid_hex[:12]  # 12 character room identifier
    return f"help_{room_id}@conference.iyou.me"