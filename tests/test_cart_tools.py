from models.actions import AddToCartAction
from tools.cart_tools import CartTools


def test_cart_mutation_is_prepared_as_pending_confirmation() -> None:
    pending = CartTools.prepare_add_to_cart(
        AddToCartAction(variant_id="v1", product_name="Kem dưỡng")
    )
    assert pending.confirmation_required is True
    assert pending.action.variant_id == "v1"

