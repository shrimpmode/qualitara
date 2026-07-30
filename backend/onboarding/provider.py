"""Mock Provider for credential validation.

Test Credentials:
- valid-123 / key-valid     → status: valid, items returned
- partial-456 / key-partial → status: partial, items + warnings
- invalid-789 / key-invalid → status: invalid, reason provided
- unavail-000 / key-unavail → raises ProviderUnavailable (503 simulation)
- Any other combination      → status: invalid
"""

from typing import TypedDict, List, Dict, Optional


class ProviderUnavailable(Exception):
    """Raised when the provider is temporarily unavailable."""
    pass


class ValidationResult(TypedDict, total=False):
    status: str
    items: List[Dict]
    warnings: List[str]
    reason: str


def validate_credentials(account_id: Optional[str], api_key: Optional[str]) -> ValidationResult:
    """Validate credentials against the mock provider."""

    if account_id == 'valid-123' and api_key == 'key-valid':
        return {
            'status': 'valid',
            'items': [
                {'id': 'item-1', 'name': 'Product A', 'sku': 'SKU-001'},
                {'id': 'item-2', 'name': 'Product B', 'sku': 'SKU-002'},
                {'id': 'item-3', 'name': 'Product C', 'sku': 'SKU-003'},
            ]
        }

    if account_id == 'partial-456' and api_key == 'key-partial':
        return {
            'status': 'partial',
            'items': [
                {'id': 'item-1', 'name': 'Product A', 'sku': 'SKU-001'},
            ],
            'warnings': [
                'Could not fetch inventory for 2 items',
                'Rate limit approaching',
            ]
        }

    if account_id == 'invalid-789' and api_key == 'key-invalid':
        return {
            'status': 'invalid',
            'reason': 'Invalid API key for the specified account'
        }

    if account_id == 'unavail-000' and api_key == 'key-unavail':
        raise ProviderUnavailable('Provider returned 503')

    # Default: invalid credentials
    return {
        'status': 'invalid',
        'reason': 'Account not found or credentials do not match'
    }
