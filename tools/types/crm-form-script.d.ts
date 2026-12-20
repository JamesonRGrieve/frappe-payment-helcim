// SPDX-License-Identifier: AGPL-3.0-or-later
// Types for Frappe CRM form scripts (the `CRM Form Script` doctype's classes). CRM evaluates each script with its
// helpers as parameters (frontend/src/data/script.js setupScript and evaluateFormClass: call, toast, formDialog,
// createDialog, router, socket, throwError) and copies the helpers and the document context onto the class
// instance (`this.doc`, `this.actions`). Copy this file only into an app that ships CRM form scripts: its globals
// are visible to every checked script. A form-script method that reads `this.doc` or sets `this.actions` says so
// with `/** @this {CrmFormScript} */`. `__` is frappe.d.ts's.

/** A CRM document as a form script sees it: its fields by name. */
interface CrmFormDoc {
	readonly name?: string;
	readonly doctype?: string;
	[field: string]: FrappeJson;
}

/** A button the script adds to the form (`this.actions`). */
interface CrmFormAction {
	readonly label: string;
	readonly onClick: () => void | Promise<void>;
}

/** `this` inside a form-script class method. */
interface CrmFormScript {
	readonly doc: CrmFormDoc;
	actions: CrmFormAction[];
}

/** One field of a formDialog (frontend/src/utils/renderFieldLayoutDialog.js). */
interface CrmDialogField {
	readonly fieldname: string;
	readonly fieldtype: string;
	readonly label?: string;
	/** A Select's choices: newline-separated text, or {label, value} pairs (form/controls/select.js set_options). */
	readonly options?: string | readonly { readonly label: string; readonly value: string }[];
	readonly reqd?: 0 | 1;
	readonly default?: FrappeValue;
}

interface CrmFormDialogOptions {
	readonly title: string;
	readonly fields?: readonly CrmDialogField[];
	readonly doctype?: string;
	readonly defaults?: Readonly<Record<string, FrappeValue>>;
	readonly required?: readonly string[];
	readonly submitLabel?: string;
	readonly cancelLabel?: string;
	readonly onSubmit?: (data: Record<string, FrappeJson>) => void | Promise<void>;
	readonly onCancel?: () => void;
}

/** frappe-ui's call: resolves with the whitelisted method's return value. */
declare function call(method: string, args?: Readonly<Record<string, FrappeJson>>): Promise<unknown>;

/** Opens a dialog; resolves with the submitted values, or null when cancelled. */
declare function formDialog(options: CrmFormDialogOptions): Promise<Record<string, FrappeJson> | null>;

/** frappe-ui's toast (frontend/src/utils/scriptToast.js). */
declare const toast: {
	(message: string): void;
	success(message: string): void;
	error(message: string): void;
	warning(message: string): void;
	info(message: string): void;
};
