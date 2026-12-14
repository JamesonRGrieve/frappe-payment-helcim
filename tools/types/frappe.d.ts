// SPDX-License-Identifier: AGPL-3.0-or-later
// Types for the parts of the Frappe v16 desk API that our form and report scripts use. Frappe ships no
// TypeScript types, and its desk loads form scripts as plain JavaScript, so the gate checks each `.js` file with
// `tsc --checkJs --strict` against these declarations (Frappe App Testing Standard, type gate). A script that
// needs more of the API adds it here, typed precisely (no `any`), in the reference copy first.

type FrappeValue = string | number | boolean | null | undefined;

interface FrappeDoc {
	readonly doctype: string;
	readonly name: string;
	readonly docstatus: 0 | 1 | 2;
	readonly [field: string]: FrappeValue | readonly FrappeDoc[];
}

interface FrappeField {
	readonly $wrapper: JQuery;
	readonly df: { readonly fieldname: string; readonly fieldtype: string; readonly label?: string };
}

type FrappeQuery = () => { filters: Record<string, FrappeValue | readonly FrappeValue[]> };

interface FrappeForm<D extends FrappeDoc = FrappeDoc> {
	readonly doc: D & { readonly __onload?: Readonly<Record<string, FrappeValue>> };
	readonly fields_dict: Readonly<Record<string, FrappeField>>;
	readonly dashboard: {
		add_comment(html: string, colour: string, permanent?: boolean): void;
	};
	is_dirty(): boolean;
	readonly doctype: string;
	is_new(): boolean;
	get_field(fieldname: string): FrappeField;
	set_value(fieldname: string, value: FrappeValue): Promise<void>;
	refresh_field(fieldname: string): void;
	add_custom_button(label: string, action: () => void, group?: string): JQuery;
	set_query(fieldname: string, query: FrappeQuery): void;
	set_query(fieldname: string, child_table: string, query: FrappeQuery): void;
	reload_doc(): Promise<void>;
}

type FrappeFormEvent<D extends FrappeDoc> = (frm: FrappeForm<D>) => void | Promise<void>;

interface FrappeCallResult<T> {
	readonly message: T;
}

interface FrappeReportFilter {
	readonly fieldname: string;
	readonly label: string;
	readonly fieldtype: "Link" | "Date" | "Select" | "Data" | "Check" | "Int" | "Currency";
	readonly options?: string;
	readonly default?: FrappeValue;
	readonly reqd?: 0 | 1;
}

interface FrappeReportView {
	get_filter(fieldname: string): {
		readonly df: { options?: string | readonly string[] };
		refresh(): void;
	};
}

interface FrappeQueryReport {
	readonly filters: readonly FrappeReportFilter[];
	readonly onload?: (report: FrappeReportView) => void;
}

interface FrappeListViewSettings<D extends FrappeDoc = FrappeDoc> {
	readonly hide_name_column?: boolean;
	readonly hide_name_filter?: boolean;
	readonly get_indicator?: (doc: D) => readonly [label: string, colour: string, filter: string] | undefined;
}

interface FrappePromptField {
	readonly fieldname: string;
	readonly label: string;
	readonly fieldtype: string;
	readonly options?: string;
	readonly reqd?: 0 | 1;
	readonly default?: FrappeValue;
	readonly depends_on?: string;
	readonly get_query?: FrappeQuery;
	readonly data?: readonly Record<string, FrappeValue>[];
	readonly fields?: readonly FrappePromptField[];
	readonly cannot_add_rows?: boolean;
	readonly in_place_edit?: boolean;
}

interface FrappeCallOptions<T> {
	readonly method: string;
	readonly args?: Record<string, FrappeValue | readonly FrappeValue[]>;
	readonly freeze?: boolean;
	readonly freeze_message?: string;
	readonly callback?: (result: FrappeCallResult<T>) => void;
	readonly error_handlers?: Readonly<Record<string, (result: FrappeCallResult<unknown>) => void>>;
}

interface FrappeDialogOptions {
	readonly title: string;
	readonly fields: readonly FrappePromptField[];
	readonly primary_action_label?: string;
	readonly primary_action?: (values: Record<string, FrappeValue | readonly Record<string, FrappeValue>[]>) => void;
}

interface FrappeDialog {
	show(): void;
	hide(): void;
}

interface FrappeMultiSelectDialogOptions<D extends FrappeDoc> {
	readonly doctype: string;
	readonly target: FrappeForm<D>;
	readonly setters: Readonly<Record<string, FrappeValue>>;
	readonly add_filters_group?: 0 | 1;
	readonly get_query?: FrappeQuery;
	readonly action: (this: { readonly dialog: FrappeDialog }, selections: readonly string[]) => void;
}

interface JQuery {
	html(markup: string): JQuery;
	find(selector: string): JQuery;
	css(props: Readonly<Record<string, string | number>>): JQuery;
	append(content: JQuery | string): JQuery;
	empty(): JQuery;
	on(event: string, handler: (event: Event) => void): JQuery;
}

declare const frappe: {
	ui: {
		form: {
			on<D extends FrappeDoc = FrappeDoc>(doctype: string, events: Record<string, FrappeFormEvent<D>>): void;
			MultiSelectDialog: new <D extends FrappeDoc>(options: FrappeMultiSelectDialogOptions<D>) => FrappeDialog;
		};
		Dialog: new (options: FrappeDialogOptions) => FrappeDialog;
	};
	call<T>(method: string, args?: Record<string, FrappeValue | readonly FrappeValue[]>): Promise<FrappeCallResult<T>>;
	call<T>(options: FrappeCallOptions<T>): Promise<FrappeCallResult<T>>;
	datetime: {
		str_to_user(value: string): string;
		get_today(): string;
		add_months(date: string, months: number): string;
		add_days(date: string, days: number): string;
		month_start(): string;
	};
	user: {
		has_role(role: string): boolean;
	};
	utils: {
		escape_html(value: string): string;
		copy_to_clipboard(text: string): void;
	};
	query_reports: Record<string, FrappeQueryReport>;
	listview_settings: Record<string, FrappeListViewSettings>;
	msgprint(message: string | { readonly title?: string; readonly message: string; readonly indicator?: string }, title?: string): void;
	show_alert(alert: { readonly message: string; readonly indicator?: string }, seconds?: number): void;
	throw(message: string): never;
	prompt(
		fields: readonly FrappePromptField[],
		callback: (values: Record<string, FrappeValue>) => void,
		title?: string,
		primary_label?: string,
	): void;
	confirm(message: string, on_yes: () => void, on_no?: () => void): void;
};

declare function $(html: string): JQuery;

declare function format_currency(value: number, currency?: string): string;

declare function __(text: string, replace?: readonly FrappeValue[], context?: string): string;
