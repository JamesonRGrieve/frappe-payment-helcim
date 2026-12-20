// SPDX-License-Identifier: AGPL-3.0-or-later
// The point-of-sale page's payment screen (ERPNext's pos_payment.js) gets a "Card Terminal" tile when a terminal takes
// one of the till's modes of payment. The cashier enters the amount beside that mode and presses the tile (till.js,
// loaded with this page). ERPNext's POS bundle loads after the page script, so the screen is extended once it is in.
/**
 * @typedef {{
 *   readonly send?: (frm: FrappeForm, after: () => void) => Promise<void>;
 *   readonly offered?: (frm: FrappeForm) => Promise<boolean>;
 * }} TerminalTill
 */

(() => {
	const TILE = "payment-helcim-terminal";

	/**
	 * @param {ErpnextPosPayment} payment
	 * @returns {Promise<void>}
	 */
	async function addTile(payment) {
		const till = /** @type {TerminalTill} */ (frappe.provide("payment_helcim"));
		const frm = payment.events.get_frm();
		if (!(till.send && till.offered) || frm.is_new() || !(await till.offered(frm))) {
			return;
		}
		const { send } = till;
		const tile = $(`<div class="payment-mode-wrapper ${TILE}">
			<button type="button" class="btn btn-default btn-block">${__("Card Terminal")}</button>
		</div>`);
		tile.on("click", () =>
			send(frm, () => {
				payment.render_payment_mode_dom();
				payment.update_totals_section();
			}),
		);
		// The screen redraws often, so the tile is replaced, never added twice.
		payment.$payment_modes.find(`.${TILE}`).remove();
		payment.$payment_modes.append(tile);
	}

	function extendPaymentScreen() {
		const screen = erpnext.PointOfSale.Payment.prototype;
		const render = screen.render_payment_mode_dom;
		/** @this {ErpnextPosPayment} */
		screen.render_payment_mode_dom = function () {
			render.call(this);
			addTile(this);
		};
	}

	frappe.require("point-of-sale.bundle.js", extendPaymentScreen);
})();
