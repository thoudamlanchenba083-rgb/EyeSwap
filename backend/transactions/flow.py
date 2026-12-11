"""Allowed moves: (current status, action) -> (who may do it, new status)."""
OPEN = ['pending', 'countered', 'accepted', 'confirmed', 'handed_over']

EXCHANGE = {
    ('pending', 'accept'): ('owner', 'accepted'),
    ('pending', 'reject'): ('owner', 'rejected'),
    ('pending', 'counter'): ('owner', 'countered'),
    ('pending', 'cancel'): ('requester', 'cancelled'),
    ('countered', 'accept'): ('requester', 'accepted'),
    ('countered', 'cancel'): ('requester', 'cancelled'),
    ('accepted', 'complete'): ('requester', 'completed'),
    ('accepted', 'cancel'): ('both', 'cancelled'),
}
ORDER = {
    ('pending', 'confirm'): ('owner', 'confirmed'),
    ('pending', 'cancel'): ('both', 'cancelled'),
    ('confirmed', 'hand_over'): ('owner', 'handed_over'),
    ('confirmed', 'cancel'): ('both', 'cancelled'),
    ('handed_over', 'complete'): ('requester', 'completed'),
}
