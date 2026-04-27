"""Domain constants for the external intelligence contour."""

from __future__ import annotations

EXTERNAL_INTELLIGENCE_SOURCE_IDS: tuple[str, ...] = (
    'polymarket_profile_flow',
    'hyperliquid_user_flow',
    'birdeye_wallet_layer',
    'etherscan_multichain_explorer',
)

EXTERNAL_INTELLIGENCE_SOURCE_LABELS: dict[str, str] = {
    'polymarket_profile_flow': 'Polymarket / profile flow',
    'hyperliquid_user_flow': 'Hyperliquid / user flow',
    'birdeye_wallet_layer': 'Birdeye / wallet layer',
    'etherscan_multichain_explorer': 'Etherscan / multichain explorer',
}