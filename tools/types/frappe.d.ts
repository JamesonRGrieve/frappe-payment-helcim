// SPDX-License-Identifier: AGPL-3.0-or-later
// Types for the parts of the Frappe v16 desk API that our form and report scripts use. Frappe ships no
// TypeScript types, and its desk loads form scripts as plain JavaScript, so the gate checks each `.js` file with
// `tsc --checkJs --strict` against these declarations (Frappe App Testing Standard, type gate). A script that
// needs more of the API adds it here, typed precisely (no `any`), in the reference copy first. Signatures follow
// frappe v16.62.2's frappe/public/js (file named beside each group).

type FrappeValue = string | number | boolean | null | undefined;

/** A JSON value, as the server sends it (frm.doc.__onload, frappe.boot, call results). */
type FrappeJson = FrappeValue | readonly FrappeJson[] | { readonly [key: string]: FrappeJson };

/** A filter value: a plain value, a list for "in", or an [operator, value] pair. */
type FrappeFilterValue =
	| FrappeValue
	| readonly FrappeValue[]
	| readonly [operator: string, value: FrappeValue | readonly FrappeValue[]];

type FrappeArgs = Record<string, FrappeValue | readonly FrappeValue[] | Readonly<Record<string, FrappeJson>>>;

interface FrappeDoc {
	readonly doctype: string;
	readonly name: string;
	readonly docstatus: 0 | 1 | 2;
	readonly [field: string]: FrappeValue | readonly FrappeDoc[];
}

/** A docfield as frappe.meta.get_docfield returns it; `formatter` may be replaced (model/meta.js). */
interface FrappeDocField {
	readonly fieldname: string;
	readonly fieldtype: string;
	readonly label?: string;
	readonly options?: string;
	formatter?: (value: FrappeValue, df: FrappeDocField, options?: Readonly<Record<string, FrappeValue>>, doc?: FrappeDoc) => string;
}

/** A child table's grid (form/grid.js). */
interface FrappeGrid {
	get_selected_children(): FrappeDoc[];
	/** form/grid.js:1637. */
	add_custom_button(label: string, click: () => void, position?: "bottom" | "top"): JQuery;
	refresh(): void;
}

interface FrappeField {
	readonly $wrapper: JQuery;
	readonly df: { readonly fieldname: string; readonly fieldtype: string; readonly label?: string; readonly options?: string };
	/** Present on Table fields only. */
	readonly grid?: FrappeGrid;
}

/** A control made outside a form (page.add_field, ui/page.js:1223). */
interface FrappeControl extends FrappeField {
	/** The input element of a data-like control (form/controls/data.js). */
	readonly $input: JQuery;
	get_value(): FrappeValue;
	set_value(value: FrappeValue): Promise<void>;
}

/** A get_query result: `query` names a whitelisted method, `filters` narrows the link's rows; either may be omitted (form/controls/link.js). */
type FrappeQuery = () => { query?: string; filters?: Record<string, FrappeFilterValue> };

/** frm.dashboard (form/dashboard.js). */
interface FrappeFormDashboard {
	add_comment(html: string, colour: string, permanent?: boolean): void;
	set_headline(html: string, colour?: string, permanent?: boolean): void;
	set_headline_alert(html: string, colour?: string, permanent?: boolean): void;
	add_indicator(label: string, colour: string): JQuery;
	add_section(html: string, label?: string | null, css_class?: string, hidden?: boolean): JQuery;
	show(): void;
}

/** frm.call's options form (form/form.js:2148): `doc` runs a controller method on the document. */
interface FrappeFormCallOptions<T> {
	readonly method: string;
	readonly doc?: FrappeDoc;
	readonly args?: FrappeArgs;
	readonly freeze?: boolean;
	readonly freeze_message?: string;
	readonly callback?: (result: FrappeCallResult<T>) => void;
}

interface FrappeForm<D extends FrappeDoc = FrappeDoc> {
	readonly doc: D & { readonly __onload?: Readonly<Record<string, FrappeJson>> };
	readonly fields_dict: Readonly<Record<string, FrappeField>>;
	readonly dashboard: FrappeFormDashboard;
	readonly $wrapper: JQuery;
	readonly perm: readonly { readonly read?: 0 | 1; readonly write?: 0 | 1 }[];
	readonly script_manager: { trigger(event: string, doctype?: string, name?: string): Promise<void> };
	readonly docname: string;
	readonly meta: { readonly is_submittable?: 0 | 1; readonly name: string };
	/** form/form.js: the user's permission on this document. */
	has_perm(ptype: string): boolean;
	is_dirty(): boolean;
	dirty(): void;
	readonly doctype: string;
	is_new(): boolean;
	get_field(fieldname: string): FrappeField;
	set_value(fieldname: string, value: FrappeValue): Promise<void>;
	refresh_field(fieldname: string): void;
	add_custom_button(label: string, action: () => void, group?: string): JQuery;
	set_query(fieldname: string, query: FrappeQuery): void;
	set_query(fieldname: string, child_table: string, query: FrappeQuery): void;
	reload_doc(): Promise<void>;
	call<T>(options: FrappeFormCallOptions<T>): Promise<FrappeCallResult<T>>;
	call<T>(method: string, args?: FrappeArgs, callback?: (result: FrappeCallResult<T>) => void): Promise<FrappeCallResult<T>>;
	set_currency_labels(fields: readonly string[], currency: string, parentfield?: string): void;
	set_df_property(
		fieldname: string,
		property: string,
		value: FrappeValue | readonly FrappeValue[],
		docname?: string,
		table_field?: string,
		table_row_name?: string | null,
	): void;
	add_child(fieldname: string, values?: Readonly<Record<string, FrappeValue>>): FrappeDoc;
	/** form/form.js:1554: a "See on Website" link in the sidebar. */
	add_web_link(path: string, label?: string): void;
	disable_save(set_dirty?: boolean): void;
	enable_save(): void;
	print_doc(): void;
}

type FrappeFormEvent<D extends FrappeDoc> = (frm: FrappeForm<D>, cdt: string, cdn: string) => void | Promise<void>;

interface FrappeCallResult<T> {
	readonly message: T;
	/** The traceback of a failed call, when the server sends one. */
	readonly exc?: string;
}

type FrappeSelectOptions = string | readonly string[] | readonly { readonly value: string; readonly label: string }[];

interface FrappeReportFilter {
	readonly fieldname: string;
	readonly label: string;
	readonly fieldtype:
		| "Link"
		| "Date"
		| "Datetime"
		| "Select"
		| "Data"
		| "Check"
		| "Int"
		| "Float"
		| "Currency"
		| "MultiSelectList"
		| "Autocomplete";
	readonly options?: FrappeSelectOptions;
	/** A MultiSelectList's default is a list (frappe.defaults.get_user_default can return one too). */
	readonly default?: FrappeValue | readonly string[];
	readonly reqd?: 0 | 1;
	readonly depends_on?: string;
	/** Help text shown under the filter. */
	readonly description?: string;
	readonly get_query?: FrappeQuery;
}

/** A query report's view (views/reports/query_report.js). */
interface FrappeReportView {
	get_filter(fieldname: string): {
		readonly df: { options?: FrappeSelectOptions };
		refresh(): void;
	};
	get_filter_value(fieldname: string, warn?: boolean): FrappeValue | readonly FrappeValue[];
	set_filter_value(fieldname: string | Readonly<Record<string, FrappeValue>>, value?: FrappeValue): Promise<void>;
}

interface FrappeReportColumn {
	readonly fieldname: string;
	readonly fieldtype?: string;
	readonly label?: string;
	readonly options?: string;
}

type FrappeReportRow = Readonly<Record<string, FrappeValue>>;

/** Frappe's own formatter, handed to a report's: it formats any value, row, column and row data it is given. */
type FrappeDefaultFormatter = (value: unknown, row: unknown, column: unknown, data: unknown) => string;

/** A report's formatter (query_report.js). The row data is undefined on the total row. */
type FrappeReportFormatter = (
	value: FrappeValue,
	row: unknown,
	column: FrappeReportColumn,
	data: FrappeReportRow | undefined,
	default_formatter: FrappeDefaultFormatter,
) => string;

interface FrappeQueryReport {
	readonly filters: readonly FrappeReportFilter[];
	readonly onload?: (report: FrappeReportView) => void;
	/** A method, so a script may type its row data as its report's own shape ({ over?: number }). */
	formatter?(...args: Parameters<FrappeReportFormatter>): string;
}

/** frappe.ui.Page (ui/page.js). */
interface FrappePage {
	readonly main: JQuery;
	add_field(df: FrappePromptField, parent?: JQuery): FrappeControl;
	add_inner_button(label: string, action: () => void, group?: string): JQuery;
	add_action_item(label: string, action: () => void, standard?: boolean): JQuery;
	set_primary_action(label: string, action: () => void): JQuery;
}

/** A list view (views/list/list_view.js), as listview_settings.onload receives it. */
interface FrappeListView {
	readonly doctype: string;
	readonly page: FrappePage;
	get_checked_items(only_docnames?: false): FrappeDoc[];
	get_checked_items(only_docnames: true): string[];
	refresh(): void;
}

interface FrappeListViewSettings<D extends FrappeDoc = FrappeDoc> {
	readonly hide_name_column?: boolean;
	readonly hide_name_filter?: boolean;
	readonly add_fields?: readonly string[];
	/** The filters a list opens with: [fieldname, operator, value]. */
	readonly filters?: readonly (readonly [fieldname: string, operator: string, value: FrappeFilterValue])[];
	readonly formatters?: Readonly<Record<string, (value: string | null, df: FrappeDocField, doc: D) => string>>;
	readonly get_indicator?: (doc: D) => readonly [label: string, colour: string, filter: string] | undefined;
	readonly onload?: (listview: FrappeListView) => void;
}

interface FrappePromptField {
	/** Section Break, Column Break and HTML fields may go without one. */
	readonly fieldname?: string;
	readonly label?: string;
	readonly fieldtype: string;
	readonly description?: string;
	readonly options?: FrappeSelectOptions;
	readonly reqd?: 0 | 1;
	readonly default?: FrappeValue;
	readonly depends_on?: string;
	readonly in_list_view?: 0 | 1;
	readonly columns?: number;
	readonly read_only?: 0 | 1;
	readonly hidden?: 0 | 1;
	readonly get_query?: FrappeQuery;
	readonly data?: readonly Record<string, FrappeValue>[];
	readonly fields?: readonly FrappePromptField[];
	readonly cannot_add_rows?: boolean;
	readonly in_place_edit?: boolean;
	/** form/grid.js:436. */
	readonly cannot_delete_rows?: boolean;
	readonly change?: () => void;
	/** A Button field's handler. */
	readonly click?: () => void;
}

interface FrappeCallOptions<T> {
	readonly method: string;
	readonly args?: FrappeArgs;
	readonly type?: "GET" | "POST";
	readonly freeze?: boolean;
	readonly freeze_message?: string;
	readonly silent?: boolean;
	readonly callback?: (result: FrappeCallResult<T>) => void;
	/** request.js:103: the failed request's jqXHR, or nothing for a status request.js handles itself. */
	readonly error?: (request?: { readonly status: number; readonly responseJSON?: Readonly<Record<string, FrappeJson>> }) => void;
	readonly error_handlers?: Readonly<Record<string, (result: FrappeCallResult<unknown>) => void>>;
}

type FrappeDialogValues = Record<string, FrappeValue | readonly Record<string, FrappeValue>[]>;

interface FrappeDialogOptions {
	readonly title: string;
	readonly fields: readonly FrappePromptField[];
	readonly primary_action_label?: string;
	readonly primary_action?: (values: FrappeDialogValues) => void;
	/** ui/field_group.js:106: leaves the first field unfocused. */
	readonly no_focus?: boolean;
}

interface FrappeDialog {
	show(): void;
	hide(): void;
	set_value(fieldname: string, value: FrappeValue): Promise<void>;
	get_value(fieldname: string): FrappeValue;
	get_values(): FrappeDialogValues | undefined;
	readonly fields_dict: Readonly<Record<string, FrappeControl>>;
}

interface FrappeMultiSelectDialogOptions<D extends FrappeDoc> {
	readonly doctype: string;
	readonly target: FrappeForm<D>;
	readonly setters: Readonly<Record<string, FrappeValue>>;
	readonly add_filters_group?: 0 | 1;
	readonly get_query?: FrappeQuery;
	readonly action: (this: { readonly dialog: FrappeDialog }, selections: readonly string[]) => void;
}

/** new frappe.ui.Scanner (scanner/index.js). */
interface FrappeScannerOptions {
	readonly dialog?: boolean;
	readonly multiple?: boolean;
	readonly on_scan: (data: { readonly decodedText: string }) => void;
}

/** The File document new frappe.ui.FileUploader hands its on_success (file_uploader/FileUploader.vue). */
interface FrappeUploadedFile {
	readonly name: string;
	readonly file_url: string;
	readonly file_name: string;
	readonly is_private: 0 | 1;
}

/** new frappe.ui.FileUploader (file_uploader/file_uploader.bundle.js); every option may be left out. */
interface FrappeFileUploaderOptions {
	readonly wrapper?: HTMLElement | JQuery;
	readonly method?: string;
	readonly doctype?: string;
	readonly docname?: string;
	readonly fieldname?: string;
	readonly folder?: string;
	readonly restrictions?: {
		readonly max_file_size?: number;
		readonly max_number_of_files?: number;
		readonly allowed_file_types?: readonly string[];
		readonly crop_image_aspect_ratio?: number;
	};
	readonly upload_notes?: string;
	readonly allow_multiple?: boolean;
	readonly as_dataurl?: boolean;
	readonly disable_file_browser?: boolean;
	readonly dialog_title?: string;
	readonly attach_doc_image?: boolean;
	readonly frm?: FrappeForm;
	readonly make_attachments_public?: boolean;
	readonly allow_web_link?: boolean;
	readonly allow_take_photo?: boolean;
	readonly allow_toggle_private?: boolean;
	readonly allow_toggle_optimize?: boolean;
	readonly allow_google_drive?: boolean;
	/** Called once per uploaded file; the response is absent for a file picked from the browser. */
	on_success?(file: FrappeUploadedFile, response?: FrappeCallResult<FrappeUploadedFile>): void;
}

interface FrappeFileUploader {
	readonly dialog?: FrappeDialog;
	upload_files(): Promise<unknown>;
}

/** frappe.views.calendar[doctype] (views/calendar/calendar.js). */
interface FrappeCalendarSettings {
	readonly field_map: Readonly<Record<string, string>>;
	/** Standard filters by docfield name, or whole filter fields. */
	readonly filters?: readonly (string | FrappePromptField)[];
	readonly get_events_method?: string;
}

/** frappe.treeview_settings[doctype] (views/treeview.js). */
interface FrappeTreeViewSettings {
	readonly onload?: (treeview: { readonly page: FrappePage }) => void;
}

/** A moment.js date (frappe bundles moment as a global). */
interface Moment {
	format(format?: string): string;
	isBefore(other: Moment | string): boolean;
	from(other: Moment | string, withoutSuffix?: boolean): string;
}

interface JQuery {
	readonly length: number;
	html(markup: string): JQuery;
	find(selector: string): JQuery;
	appendTo(target: JQuery | string | HTMLElement): JQuery;
	prependTo(target: JQuery | string | HTMLElement): JQuery;
	text(value: string | number): JQuery;
	text(): string;
	children(selector?: string): JQuery;
	slice(start: number, end?: number): JQuery;
	css(props: Readonly<Record<string, string | number>>): JQuery;
	append(content: JQuery | string): JQuery;
	prepend(content: JQuery | string): JQuery;
	empty(): JQuery;
	remove(): JQuery;
	parent(): JQuery;
	is(selector: string): boolean;
	addClass(classes: string): JQuery;
	toggleClass(classes: string, state?: boolean): JQuery;
	toggle(show?: boolean): JQuery;
	ready(handler: () => void): JQuery;
	on(event: string, handler: (event: Event) => void): JQuery;
}

declare const frappe: {
	boot: Readonly<Record<string, unknown>>;
	csrf_token: string;
	ui: {
		form: {
			on<D extends FrappeDoc = FrappeDoc>(doctype: string, events: Record<string, FrappeFormEvent<D>>): void;
			on<D extends FrappeDoc = FrappeDoc>(doctype: string, fieldname: string, handler: FrappeFormEvent<D>): void;
			MultiSelectDialog: new <D extends FrappeDoc>(options: FrappeMultiSelectDialogOptions<D>) => FrappeDialog;
		};
		Dialog: new (options: FrappeDialogOptions) => FrappeDialog;
		Scanner: new (options: FrappeScannerOptions) => { readonly dialog?: FrappeDialog };
		FileUploader: new (options?: FrappeFileUploaderOptions) => FrappeFileUploader;
		make_app_page(options: { readonly parent: HTMLElement; readonly title: string; readonly single_column?: boolean }): FrappePage;
	};
	call<T>(method: string, args?: FrappeArgs): Promise<FrappeCallResult<T>>;
	call<T>(options: FrappeCallOptions<T>): Promise<FrappeCallResult<T>>;
	/** request.js: resolves with the result's message. */
	xcall<T>(method: string, args?: FrappeArgs): Promise<T>;
	/** assets.js: loads the files once (a bundle name or asset paths); the callback runs when all are loaded. */
	require(files: string | readonly string[], callback?: () => void): Promise<void>;
	datetime: {
		str_to_user(value: string): string;
		get_today(): string;
		/** utils/datetime.js:222: moment_to_date_obj when as_obj, else the date in the default format. */
		now_date(as_obj?: false): string;
		now_date(as_obj: true): Date;
		/** utils/datetime.js:89: moment(d1).diff(d2, "days"). */
		get_day_diff(d1: string | Date | Moment, d2: string | Date | Moment): number;
		now_datetime(): string;
		system_datetime(as_obj?: false): string;
		system_datetime(as_obj: true): Moment;
		comment_when(datetime: string, mini?: boolean): string;
		prettyDate(datetime: string): string;
		get_user_time_fmt(): string;
		get_user_date_fmt(): string;
		add_months(date: string, months: number): string;
		add_days(date: string, days: number): string;
		month_start(): string;
	};
	defaults: {
		get_user_default(key: string): FrappeValue | readonly string[];
	};
	user: {
		has_role(role: string): boolean;
	};
	utils: {
		escape_html(value: string): string;
		copy_to_clipboard(text: string): void;
	};
	db: {
		get_value<T extends Readonly<Record<string, FrappeValue>>>(
			doctype: string,
			filters: string | Readonly<Record<string, FrappeFilterValue>>,
			fieldname: string | readonly string[],
		): Promise<FrappeCallResult<T>>;
		get_list<T extends Readonly<Record<string, FrappeValue>>>(
			doctype: string,
			args?: {
				readonly filters?: Readonly<Record<string, FrappeFilterValue>>;
				readonly fields?: readonly string[];
				readonly limit?: number;
				readonly order_by?: string;
			},
		): Promise<T[]>;
	};
	model: {
		with_doctype(doctype: string, callback?: () => void): Promise<void>;
		get_new_doc(doctype: string, parent_doc?: FrappeDoc, parentfield?: string): FrappeDoc;
		add_child(parent_doc: FrappeDoc, doctype: string, parentfield: string): FrappeDoc;
		/** model/create_new.js:254: with two arguments, the second is the table's fieldname. */
		add_child(parent_doc: FrappeDoc, parentfield: string): FrappeDoc;
		set_value(doctype: string, name: string, fieldname: string, value: FrappeValue): Promise<void>;
		clear_doc(doctype: string, name: string): void;
	};
	meta: {
		get_docfield(doctype: string, fieldname: string, name?: string): FrappeDocField;
	};
	form: {
		formatters: {
			Currency(value: FrappeValue, df?: FrappeDocField, options?: Readonly<Record<string, FrappeValue>>, doc?: FrappeDoc): string;
		};
	};
	router: {
		slug(name: string): string;
		on(event: "change", handler: () => void): void;
	};
	set_route(...parts: (string | Readonly<Record<string, FrappeValue>>)[]): Promise<void>;
	get_route(): string[];
	/** model/create_new.js:407: opens the new form; File opens the uploader instead and returns nothing. */
	new_doc(doctype: string, opts?: Readonly<Record<string, FrappeValue>>, init_callback?: (doc: FrappeDoc) => void): Promise<void> | undefined;
	provide(namespace: string): Record<string, unknown>;
	pages: Record<string, { on_page_load?: (wrapper: HTMLElement) => void }>;
	views: { calendar: Record<string, FrappeCalendarSettings> };
	treeview_settings: Record<string, FrappeTreeViewSettings>;
	query_reports: Record<string, FrappeQueryReport>;
	listview_settings: Record<string, FrappeListViewSettings>;
	msgprint(message: string | { readonly title?: string; readonly message: string; readonly indicator?: string }, title?: string): void;
	show_alert(alert: string | { readonly message: string; readonly indicator?: string }, seconds?: number): void;
	throw(message: string): never;
	prompt(
		fields: FrappePromptField | readonly FrappePromptField[],
		callback: (values: Record<string, FrappeValue>) => void,
		title?: string,
		primary_label?: string,
	): void;
	confirm(message: string, on_yes: () => void, on_no?: () => void): void;
};

/** The form the desk last opened (form/form.js). */
declare const cur_frm: FrappeForm;

declare function $(selector: string | Document | HTMLElement): JQuery;

declare function moment(value?: string | Date): Moment;

declare function format_currency(value: number, currency?: string): string;

/** utils/number_format.js:8. */
declare function flt(value: FrappeValue, precision?: number): number;

/** utils/number_format.js:90. */
declare function format_number(value: FrappeValue, format?: string, decimals?: number): string;

/** utils/pretty_date.js:81. */
declare function comment_when(datetime: string, mini?: boolean): string;

declare function __(text: string, replace?: readonly FrappeValue[], context?: string): string;
