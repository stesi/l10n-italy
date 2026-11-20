# Copyright 2026 Michele Di Croce
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from lxml import etree

from odoo import Command, fields
from odoo.tests import tagged
from odoo.tools import file_open

from odoo.addons.account_banking_sepa_direct_debit.tests.common import (
    AccountBankingSepaDirectDebitCommon,
)


@tagged("post_install", "-at_install")
class TestCbiSdd(AccountBankingSepaDirectDebitCommon):
    def _generate(self, method_xmlid):
        method = self.env.ref(f"l10n_it_sdd_cbi.{method_xmlid}")
        self.bank_journal.inbound_payment_method_line_ids = [
            Command.create(
                {
                    "payment_method_id": method.id,
                    "payment_account_id": self.account_expense_company_B.id,
                }
            )
        ]
        self.payment_mode.write(
            {
                "payment_method_id": method.id,
                "initiating_party_issuer": "CBI",
                "initiating_party_identifier": "ABCDE12345",
            }
        )
        invoice = self.invoice_model.create(
            {
                "partner_id": self.partner_agrolait.id,
                "currency_id": self.eur_currency.id,
                "move_type": "out_invoice",
                "journal_id": self.journal_sale_company_B.id,
                "date": fields.Date.today(),
                "payment_mode_id": self.payment_mode.id,
                "mandate_id": self.mandate2.id,
                "invoice_line_ids": [
                    Command.create(
                        {
                            "name": "Great service",
                            "quantity": 1,
                            "account_id": self.account_revenue_company_B.id,
                            "price_unit": 42.0,
                        }
                    )
                ],
            }
        )
        invoice.action_post()
        action = invoice.create_account_payment_line()
        order = self.payment_order_model.browse(action["res_id"])
        order._compute_sepa()
        order.draft2open()
        action = order.open2generated()
        xml_root = etree.fromstring(
            bytes(self.attachment_model.browse(action["res_id"]).raw)
        )
        xsd_path = f"l10n_it_sdd_cbi/data/{method.pain_version}.xsd"
        with file_open(xsd_path) as xsd_file:
            etree.XMLSchema(etree.parse(xsd_file)).assertValid(xml_root)
        return xml_root

    def test_generate_00_01_00(self):
        xml_root = self._generate("cbi_sdd_italy_00_01_00")
        self.assertEqual(etree.QName(xml_root).localname, "CBIBdySDDReq")

    def test_generate_00_01_01(self):
        xml_root = self._generate("cbi_sdd_italy_00_01_01")
        self.assertEqual(
            xml_root.xpath("//*[local-name()='PhyMsgTpCd']")[0].text, "INC-SDDC-01"
        )
