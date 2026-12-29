"""Setup-time policy construction for explicitly selected existing NIC profiles.

No policy installation, profile creation or network mutation occurs here.
"""
from win95lx.control_panel.network_service import approve_hardware_profile,validate_policy,hardware_identity


def prepare_policy(state,identifiers,peer_uid,reader=hardware_identity):
    validate_policy({'schema':2,'peer_uid':peer_uid,'profiles':[]})
    state.validate();identifiers=tuple(identifiers)
    if not identifiers or len(identifiers)>32 or len(set(identifiers))!=len(identifiers):raise ValueError('Choose distinct existing network profiles.')
    actual={row.uuid:row for row in state.connections}
    if any(identity not in actual for identity in identifiers):raise ValueError('A selected network profile is no longer available.')
    rows=[approve_hardware_profile(actual[identity],reader)for identity in identifiers]
    policy={'schema':2,'peer_uid':peer_uid,'profiles':rows}
    validate_policy(policy)
    return policy
