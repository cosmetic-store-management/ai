from models.actions import AddToCartAction, PendingAction


class CartTools:
    """Preparation-only cart tools; mutation requires an explicit confirmation."""

    @staticmethod
    def prepare_add_to_cart(action: AddToCartAction) -> PendingAction:
        return PendingAction(action=action)

