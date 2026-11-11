# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo.tests import TransactionCase


class TestDeliveryNoteOrderLink(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "Mario Rossi"})
        cls.product = cls.env["product.product"].create(
            {
                "name": "Storable product",
                "is_storable": True,
                "list_price": 10.0,
                "standard_price": 5.0,
            }
        )
        cls.env["stock.quant"]._update_available_quantity(
            cls.product, cls.env.ref("stock.stock_location_stock"), 100
        )

    def test_sale_order_delivery_note(self):
        order = self.env["sale.order"].create(
            {
                "partner_id": self.partner.id,
                "order_line": [
                    (
                        0,
                        0,
                        {
                            "product_id": self.product.id,
                            "product_uom_qty": 1,
                        },
                    )
                ],
            }
        )
        order.action_confirm()
        self.assertEqual(order.delivery_note_count, 0)
        self.assertEqual(
            order.goto_delivery_notes(), {"type": "ir.actions.act_window_close"}
        )
