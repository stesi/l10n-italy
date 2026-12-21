// Copyright 2025 Michele Di Croce - Stesi Consulting Srl
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

import {ReportAction} from "@web/webclient/actions/reports/report_action";
import {patch} from "@web/core/utils/patch";

const REPORT_NAME = "l10n_it_financial_statements_report.report";
const XLSX_REPORT_NAME = "l10n_it_financial_statements_report.report_xlsx";

function toTitleCase(str) {
    return str
        .replaceAll(".", " ")
        .replace(
            /\w\S*/g,
            (txt) => `${txt.charAt(0).toUpperCase()}${txt.substr(1).toLowerCase()}`
        );
}

patch(ReportAction.prototype, {
    get isFinancialStatementsReport() {
        return this.props.report_name === REPORT_NAME;
    },

    onIframeLoaded(ev) {
        super.onIframeLoaded(...arguments);
        if (!this.isFinancialStatementsReport) {
            return;
        }
        // Link every [res-model][domain] element to the matching list view.
        const doc = ev.currentTarget.contentDocument;
        for (const element of doc.querySelectorAll("[res-model][domain]")) {
            const wrapper = doc.createElement("a");
            wrapper.setAttribute("href", "#");
            wrapper.addEventListener("click", (clickEv) => {
                clickEv.preventDefault();
                this.action.doAction({
                    type: "ir.actions.act_window",
                    res_model: element.getAttribute("res-model"),
                    domain: element.getAttribute("domain"),
                    name: toTitleCase(element.getAttribute("res-model")),
                    views: [
                        [false, "list"],
                        [false, "form"],
                    ],
                });
            });
            element.parentNode.insertBefore(wrapper, element);
            wrapper.appendChild(element);
        }
    },

    exportFinancialStatements() {
        this.action.doAction({
            type: "ir.actions.report",
            report_type: "xlsx",
            report_name: XLSX_REPORT_NAME,
            data: this.props.data || {},
            context: this.props.context || {},
            display_name: this.title,
        });
    },
});
