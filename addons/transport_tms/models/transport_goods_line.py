from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class TransportGoodsLine(models.Model):
    _name = "transport.goods.line"

    # INTERNAL ONLY (hidden in views)
    product_id = fields.Many2one(
        "product.product",
        string="Internal Product",
        required=True,
        ondelete="restrict",
    )
    booking_id = fields.Many2one("transport.booking", required=True, ondelete="cascade")

    goods_invoice_number = fields.Char(string="Invoice No")
    goods_type_id = fields.Many2one(
        "transport.goods.type",
        string="Goods Type",
        required=True,
        ondelete="cascade",
    )

    description = fields.Char()
    qty = fields.Float(default=1)
    actual_weight = fields.Float()
    charged_weight = fields.Float()
    goods_value = fields.Monetary()
    unit_id = fields.Many2one("uom.uom", string="Unit", required=True)

    currency_id = fields.Many2one(
        "res.currency", default=lambda self: self.env.company.currency_id, required=True
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("cancelled", "cancelled"),
        ],
        string="Status",
        default="draft",
    )
    delivery_location_id = fields.Many2one(
        "transport.location",
        string="Delivery Location",
        help="Final delivery spoke / customer location",
    )

    @api.model
    def create(self, vals):
        if not vals.get("product_id"):
            unit = self.env["uom.uom"].browse(vals.get("unit_id"))
            if not unit:
                raise ValidationError("Unit is required to create goods product.")

            product = self.env["product.product"].create(
                {
                    "name": vals.get("name", "Goods"),
                    "type": "product",
                    "uom_id": unit.id,
                    "uom_po_id": unit.id,
                    "tracking": "none",
                }
            )
            vals["product_id"] = product.id

        return super().create(vals)

   