// SPDX-License-Identifier: AGPL-3.0-or-later
// Types for the parts of ERPNext v16.62.0's point-of-sale page (erpnext/selling/page/point_of_sale, loaded as
// point-of-sale.bundle.js) that an app extends (first: gift_cards' POS tile): the payment screen's component.

/** pos_payment.js: the payment screen. `events.get_frm()` is the page's hidden invoice form. */
interface ErpnextPosPayment {
	readonly events: { get_frm(): FrappeForm };
	readonly $payment_modes: JQuery;
	render_payment_mode_dom(): void;
	update_totals_section(doc?: FrappeDoc): void;
}

declare const erpnext: {
	readonly PointOfSale: {
		readonly Payment: { readonly prototype: ErpnextPosPayment };
	};
};
