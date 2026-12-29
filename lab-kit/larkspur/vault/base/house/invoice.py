"""What the winner owes."""
from .premium import buyers_premium


def invoice(hammer_cents, deposit_cents=0):
    premium = buyers_premium(hammer_cents)
    total = hammer_cents + premium
    return {
        "hammer": hammer_cents,
        "premium": premium,
        "total": total,
        "due": total - deposit_cents,
    }
