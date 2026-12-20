// SPDX-License-Identifier: AGPL-3.0-or-later
// Sending an amount to a card terminal from a till invoice (a POS Invoice, or a Sales Invoice with Include Payment).
// The server reads the amount from the saved invoice (payment_helcim/till.py); this asks how the request stands every
// few seconds and puts the approved amount and its reference on the payment row. Closing the window or the browser
// loses nothing: pressing the button again picks up the same request.
/**
 * @typedef {"choose" | "waiting" | "paid" | "declined" | "cancelled" | "unknown"} TerminalStatus
 * @typedef {{
 *   readonly status: TerminalStatus;
 *   readonly choices?: readonly { readonly name: string; readonly label: string }[];
 *   readonly request?: string;
 *   readonly terminal_name?: string;
 *   readonly row?: string;
 *   readonly mode_of_payment?: string;
 *   readonly amount?: number;
 *   readonly currency?: string;
 *   readonly reference_no?: string;
 *   readonly reason?: string;
 * }} TerminalAnswer
 * @typedef {FrappeDoc & {
 *   readonly mode_of_payment?: string;
 *   readonly amount?: number;
 *   readonly reference_no?: string | null;
 * }} TerminalPaymentRow
 * @typedef {FrappeDoc & {
 *   readonly is_pos?: 0 | 1;
 *   readonly payments?: readonly TerminalPaymentRow[];
 * }} TerminalInvoice
 * @typedef {FrappeForm<TerminalInvoice> & { save(): Promise<void> }} TerminalForm
 */

(() => {
	const SERVER = "payment_helcim.till";
	const POLL_MILLISECONDS = 2500;

	/**
	 * @param {string} method
	 * @param {Record<string, string>} args
	 * @returns {Promise<TerminalAnswer>}
	 */
	const ask = (method, args) => frappe.xcall(`${SERVER}.${method}`, args);

	/** @param {TerminalForm} frm */
	const invoice = (frm) => ({ doctype: frm.doctype, name: frm.docname });

	const pause = () =>
		/** @type {Promise<void>} */ (new Promise((resolve) => setTimeout(resolve, POLL_MILLISECONDS)));

	/**
	 * Puts what the terminal approved on the invoice and saves it.
	 * @param {TerminalForm} frm
	 * @param {TerminalAnswer} answer
	 */
	async function fillRow(frm, answer) {
		const rows = frm.doc.payments ?? [];
		const row =
			rows.find((item) => item.name === answer.row) ??
			rows.find((item) => item.mode_of_payment === answer.mode_of_payment && !item.reference_no);
		if (!row) {
			frappe.msgprint(
				__("Add {0} to the payments, then press Card Terminal again.", [String(answer.mode_of_payment)]),
			);
			return;
		}
		await frappe.model.set_value(row.doctype, row.name, "amount", answer.amount ?? 0);
		await frappe.model.set_value(row.doctype, row.name, "reference_no", answer.reference_no ?? "");
		frm.refresh_field("payments");
		await frm.save();
	}

	/** @param {TerminalAnswer} answer */
	function waitingWindow(answer) {
		const amount = format_currency(Math.abs(answer.amount ?? 0), answer.currency);
		const dialog = new frappe.ui.Dialog({
			title: __("Card Terminal"),
			fields: [
				{
					fieldname: "message",
					fieldtype: "HTML",
					label: "",
					options: frappe.utils.escape_html(
						__("{0} is on {1}. Waiting for the customer…", [amount, String(answer.terminal_name)]),
					),
				},
			],
			primary_action_label: __("Cancel Payment"),
			primary_action: () => {
				ask("stop", { request: String(answer.request) }).then((stopped) => {
					if (stopped.status === "waiting" && stopped.reason) {
						frappe.show_alert({ message: stopped.reason, indicator: "orange" });
					}
				});
			},
		});
		dialog.show();
		return dialog;
	}

	/**
	 * Asks until the request has ended.
	 * @param {TerminalAnswer} first
	 * @returns {Promise<TerminalAnswer>}
	 */
	async function ended(first) {
		let answer = first;
		while (answer.status === "waiting" || answer.status === "unknown") {
			await pause();
			answer = await ask("watch", { request: String(first.request) });
		}
		return answer;
	}

	/**
	 * @param {TerminalAnswer} first
	 * @returns {Promise<TerminalAnswer>}
	 */
	async function follow(first) {
		const dialog = first.status === "waiting" || first.status === "unknown" ? waitingWindow(first) : null;
		const answer = await ended(first).finally(() => dialog?.hide());
		if (answer.status === "cancelled") {
			frappe.show_alert({ message: __("The terminal payment was cancelled."), indicator: "orange" });
		} else if (answer.status === "declined") {
			frappe.msgprint({ title: __("Card Terminal"), message: answer.reason || __("The card was declined.") });
		}
		return answer;
	}

	/**
	 * @param {TerminalForm} frm
	 * @param {() => void} after what the screen redraws once the row is filled
	 * @param {string} [terminal]
	 * @returns {Promise<void>}
	 */
	async function send(frm, after, terminal = "") {
		if (frm.is_dirty()) {
			await frm.save();
		}
		const first = await ask("send", { ...invoice(frm), terminal });
		if (first.status === "choose") {
			choose(first, (name) => send(frm, after, name));
			return;
		}
		const answer = await follow(first);
		if (answer.status === "paid") {
			await fillRow(frm, answer);
			after();
			frappe.show_alert({ message: __("The card payment is approved."), indicator: "green" });
		}
	}

	/**
	 * @param {TerminalAnswer} answer
	 * @param {(name: string) => void} chosen
	 */
	function choose(answer, chosen) {
		const choices = answer.choices ?? [];
		frappe.prompt(
			[
				{
					fieldname: "terminal",
					label: __("Terminal"),
					fieldtype: "Select",
					reqd: 1,
					options: choices.map((choice) => ({ value: choice.name, label: choice.label })),
				},
			],
			(values) => chosen(String(values.terminal)),
			__("Which terminal?"),
			__("Send"),
		);
	}

	/**
	 * @param {TerminalForm} frm
	 * @returns {Promise<void>}
	 */
	async function giveBack(frm) {
		const answer = await follow(await ask("give_back", invoice(frm)));
		if (answer.status === "paid") {
			await frm.reload_doc();
			frappe.show_alert({ message: __("The card payment is refunded."), indicator: "green" });
		}
	}

	/**
	 * @param {TerminalForm} frm
	 * @returns {Promise<boolean>}
	 */
	const offered = (frm) => frappe.xcall(`${SERVER}.offered`, invoice(frm));

	/** @param {TerminalForm} frm */
	async function showButtons(frm) {
		if (frm.doc.docstatus !== 0 || !frm.doc.is_pos || frm.is_new() || !(await offered(frm))) {
			return;
		}
		frm.add_custom_button(__("Card Terminal"), () => send(frm, () => undefined));
		if ((frm.doc.payments ?? []).some((row) => row.reference_no)) {
			frm.add_custom_button(__("Refund Terminal Payment"), () =>
				frappe.confirm(__("Refund the card payment on this invoice?"), () => giveBack(frm)),
			);
		}
	}

	// The point-of-sale page sends the same way from its payment screen (pos_till.js).
	Object.assign(frappe.provide("payment_helcim"), { send, offered });

	for (const doctype of ["Sales Invoice", "POS Invoice"]) {
		frappe.ui.form.on(
			doctype,
			/** @type {Record<string, FrappeFormEvent<TerminalInvoice>>} */ ({
				refresh: (frm) => showButtons(/** @type {TerminalForm} */ (frm)),
			}),
		);
	}
})();
