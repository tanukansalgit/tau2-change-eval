"""Reproduce the retail modify_pending_order_items bug on the shipped retail database.

Finds a pending order with two items from different products, swaps each to another available
variant of its own product (with different prices), and checks the stored price and options of
each modified item against the catalog.

Usage: uv run python research/scripts/repro_modify_bug.py
"""

from tau2.domains.retail.environment import get_environment


def find_case(db):
    for order in db.orders.values():
        if order.status != "pending":
            continue
        picks = []
        for item in order.items:
            if any(p[0].product_id == item.product_id for p in picks):
                continue
            product = db.products[item.product_id]
            new = next(
                (
                    v
                    for v in product.variants.values()
                    if v.available and v.item_id != item.item_id and v.price != item.price
                ),
                None,
            )
            if new:
                picks.append((item, new))
        if len(picks) >= 2 and picks[0][1].price != picks[1][1].price:
            return order, picks[:2]
    raise RuntimeError("no suitable order found")


def main():
    env = get_environment()
    tools = env.tools
    db = tools.db
    order, picks = find_case(db)
    payment = order.payment_history[0].payment_method_id
    expected_diff = sum(new.price - old.price for old, new in picks)
    print(f"order {order.order_id}, payment {payment}")
    for old, new in picks:
        print(f"  {old.name}: {old.item_id} ${old.price} -> {new.item_id} ${new.price} {new.options}")

    result = tools.modify_pending_order_items(
        order_id=order.order_id,
        item_ids=[old.item_id for old, _ in picks],
        new_item_ids=[new.item_id for _, new in picks],
        payment_method_id=payment,
    )

    charged = result.payment_history[-1]
    print(f"\npayment record: {charged.transaction_type} ${charged.amount} (expected ${abs(round(expected_diff, 2))})")
    wrong = 0
    for _, new in picks:
        stored = next(i for i in result.items if i.item_id == new.item_id)
        ok = stored.price == new.price and stored.options == new.options
        wrong += not ok
        print(
            f"  {stored.item_id}: stored ${stored.price} {stored.options} | catalog ${new.price} {new.options}"
            f" -> {'OK' if ok else 'WRONG'}"
        )
    print(f"\n{'BUG REPRODUCED' if wrong else 'no bug'}: {wrong} of {len(picks)} items have wrong price/options")


if __name__ == "__main__":
    main()
